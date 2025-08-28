import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.graph import StateGraph

from .tools import get_available_tools
from .memory import ConversationMemory

# Load environment variables
load_dotenv()


class ConversationalAgent:
    """Main conversational agent using LangChain and OpenAI"""
    
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.1):
        """Initialize the conversational agent"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # Initialize OpenAI chat model
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            openai_api_key=self.api_key,
            streaming=True
        )
        
        # Get available tools
        self.tools = get_available_tools()
        
        # Bind tools to the model
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        # Set up memory
        self.memory = ConversationMemory()
        
        # Create the agent using LangGraph
        self.agent_executor = create_react_agent(
            self.llm_with_tools,
            self.tools,
            checkpointer=self.memory.get_checkpointer()
        )
        
        # System prompt for the agent
        self.system_prompt = """You are a helpful conversational assistant that can schedule meetings and send emails.

Your capabilities:
1. **Meeting Scheduling**: You can schedule meetings by extracting title, date, time, and participants from user requests.
2. **Email Composition**: You can compose and send emails by extracting recipient, subject, and body from user requests.
3. **Natural Conversation**: You can engage in friendly conversation and help users with their requests.

Guidelines:
- Always be helpful and friendly
- When users want to schedule meetings or send emails, extract all necessary information
- If information is missing, ask for it politely
- Before executing any action (meeting or email), ask for confirmation
- Use the appropriate tools when the user's intent is clear
- For date/time, be flexible with natural language (e.g., "tomorrow", "next Monday", "3pm")
- Maintain conversation context and remember what was discussed

Examples of what you can help with:
- "Schedule a meeting with John tomorrow at 2pm"
- "Send an email to sarah@company.com about the project update"
- "Book a project review meeting for next Friday"
- "Email the team saying the meeting is postponed"

Always confirm actions before executing them."""

    def get_response(self, message: str, thread_id: str = "default") -> Dict[str, Any]:
        """Get response from the agent"""
        try:
            # Get thread configuration
            config = self.memory.get_thread_config(thread_id)
            
            # Prepare messages with system prompt
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=message)
            ]
            
            # Invoke the agent
            response = self.agent_executor.invoke(
                {"messages": messages},
                config=config
            )
            
            # Extract the response message
            if response and "messages" in response:
                last_message = response["messages"][-1]
                if hasattr(last_message, 'content'):
                    response_text = last_message.content
                else:
                    response_text = str(last_message)
            else:
                response_text = "I'm sorry, I couldn't process your request."
            
            return {
                "response": response_text,
                "thread_id": thread_id,
                "tool_calls": self._extract_tool_calls(response)
            }
            
        except Exception as e:
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}",
                "thread_id": thread_id,
                "tool_calls": []
            }

    def stream_response(self, message: str, thread_id: str = "default"):
        """Stream response from the agent"""
        try:
            config = self.memory.get_thread_config(thread_id)
            
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=message)
            ]
            
            # Stream the response
            for chunk in self.agent_executor.stream(
                {"messages": messages},
                config=config
            ):
                if chunk and "messages" in chunk:
                    for msg in chunk["messages"]:
                        if hasattr(msg, 'content') and msg.content:
                            yield msg.content
                        
        except Exception as e:
            yield f"Error: {str(e)}"

    def _extract_tool_calls(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract tool calls from the response"""
        tool_calls = []
        
        if "messages" in response:
            for message in response["messages"]:
                if hasattr(message, 'tool_calls') and message.tool_calls:
                    for tool_call in message.tool_calls:
                        tool_calls.append({
                            "name": tool_call.get("name", ""),
                            "args": tool_call.get("args", {}),
                            "id": tool_call.get("id", "")
                        })
        
        return tool_calls

    def get_conversation_state(self, thread_id: str = "default") -> Dict[str, Any]:
        """Get current conversation state"""
        return self.memory.get_conversation_state(thread_id)

    def clear_conversation(self, thread_id: str = "default"):
        """Clear conversation history"""
        self.memory.clear_conversation_state(thread_id)