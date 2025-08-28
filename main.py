import gradio as gr
import os
import json
from datetime import datetime
from typing import List, Tuple, Dict, Any
import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor

from agent import ConversationalAgent


class GradioInterface:
    """Gradio interface for the conversational assistant"""
    
    def __init__(self):
        """Initialize the Gradio interface"""
        self.agent = None
        self.current_thread_id = "main_conversation"
        self.conversation_history = []
        self.executor = ThreadPoolExecutor(max_workers=2)
        
        # Initialize agent with error handling
        try:
            self.agent = ConversationalAgent(model_name="gpt-4o-mini", temperature=0.1)
            self.status_message = "✅ Agent initialized successfully!"
        except Exception as e:
            self.status_message = f"❌ Error initializing agent: {str(e)}\nPlease check your OPENAI_API_KEY in .env file"
    
    def chat_response(self, message: str, history: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], str, str]:
        """Handle chat response with streaming"""
        if not self.agent:
            error_msg = "Agent not initialized. Please check your OpenAI API key."
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_msg})
            return history, "", self._get_state_info()
        
        if not message.strip():
            return history, "", self._get_state_info()
        
        try:
            # Get response from agent
            result = self.agent.get_response(message, self.current_thread_id)
            response_text = result.get("response", "Sorry, I couldn't process your request.")
            
            # Add to conversation history
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": response_text})
            
            # Store in internal history for state tracking
            self.conversation_history = history
            
            return history, "", self._get_state_info()
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_msg})
            return history, "", self._get_state_info()
    
    def streaming_chat_response(self, message: str, history: List[Dict[str, str]]):
        """Handle streaming chat response"""
        if not self.agent:
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": "Agent not initialized. Please check your OpenAI API key."})
            yield history, ""
            return
        
        if not message.strip():
            yield history, ""
            return
        
        # Add user message to history
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": ""})
        
        try:
            # Collect streaming response
            full_response = ""
            
            # Get the response (non-streaming for now due to complexity)
            result = self.agent.get_response(message, self.current_thread_id)
            full_response = result.get("response", "Sorry, I couldn't process your request.")
            
            # Update the last response in history
            history[-1]["content"] = full_response
            
            yield history, ""
            
        except Exception as e:
            history[-1]["content"] = f"Error: {str(e)}"
            yield history, ""
    
    def _get_state_info(self) -> str:
        """Get current state information for display"""
        if not self.agent:
            return "**Status:** Agent not initialized"
        
        try:
            state = self.agent.get_conversation_state(self.current_thread_id)
            
            # Get recent outbox files
            outbox_files = self._get_recent_outbox_files()
            
            state_info = f"""**Agent Status:** Active 🟢

**Conversation Thread:** {self.current_thread_id}

**Recent Actions:**
{outbox_files}

**Tools Available:**
• 📅 Meeting Scheduler
• 📧 Email Composer
• 💬 Natural Conversation
"""
            
            return state_info
            
        except Exception as e:
            return f"**Status:** Error getting state: {str(e)}"
    
    def _get_recent_outbox_files(self, limit: int = 5) -> str:
        """Get recent outbox files for display"""
        try:
            outbox_dir = "/mnt/d/person/Ai Assestement/outbox"
            if not os.path.exists(outbox_dir):
                return "No actions executed yet"
            
            files = []
            for filename in os.listdir(outbox_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(outbox_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                        files.append((filename, data))
                    except:
                        continue
            
            # Sort by creation time (from filename timestamp)
            files.sort(key=lambda x: x[0], reverse=True)
            
            if not files:
                return "No actions executed yet"
            
            recent_files = files[:limit]
            result = []
            
            for filename, data in recent_files:
                action_type = data.get('type', 'unknown')
                if action_type == 'meeting':
                    result.append(f"📅 {data.get('title', 'Meeting')} - {data.get('date', '')} {data.get('time', '')}")
                elif action_type == 'email':
                    result.append(f"📧 To: {data.get('recipient', '')} - {data.get('subject', '')}")
                else:
                    result.append(f"📄 {filename}")
            
            return "\n".join(result) if result else "No actions executed yet"
            
        except Exception as e:
            return f"Error reading outbox: {str(e)}"
    
    def clear_conversation(self):
        """Clear the current conversation"""
        if self.agent:
            self.agent.clear_conversation(self.current_thread_id)
        
        self.conversation_history = []
        return [], "", self._get_state_info()
    
    def create_interface(self):
        """Create and return the Gradio interface"""
        
        # Custom CSS for better styling
        css = """
        .chat-container .message-wrap .message {
            font-size: 14px !important;
        }
        .state-panel {
            background-color: #f8f9fa;
            border-radius: 8px;
            padding: 10px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 12px;
        }
        """
        
        with gr.Blocks(
            title="🤖 LangChain Conversational Assistant",
            css=css,
            theme=gr.themes.Soft()
        ) as interface:
            
            gr.HTML("""
            <div style="text-align: center; margin-bottom: 20px;">
                <h1>🤖 LangChain Conversational Assistant</h1>
                <p>Powered by OpenAI GPT-4 • Built with LangChain & LangGraph</p>
            </div>
            """)
            
            with gr.Row():
                with gr.Column(scale=2):
                    chatbot = gr.Chatbot(
                        height=500,
                        label="💬 Chat",
                        show_label=True,
                        container=True,
                        type="messages"
                    )
                    
                    with gr.Row():
                        msg_textbox = gr.Textbox(
                            placeholder="Type your message here... (e.g., 'Schedule a meeting with John tomorrow at 2pm')",
                            label="Your Message",
                            lines=2,
                            max_lines=4,
                            scale=4
                        )
                        
                    with gr.Row():
                        send_btn = gr.Button("Send 📤", variant="primary", scale=1)
                        clear_btn = gr.Button("Clear 🗑️", variant="secondary", scale=1)
                
                with gr.Column(scale=1):
                    state_display = gr.Markdown(
                        value=self._get_state_info(),
                        label="🔍 Agent State",
                        elem_classes=["state-panel"]
                    )
                    
            
            # Event handlers
            def handle_send(message, history):
                return self.chat_response(message, history)
            
            def handle_clear():
                return self.clear_conversation()
            
            # Connect events
            send_btn.click(
                handle_send,
                inputs=[msg_textbox, chatbot],
                outputs=[chatbot, msg_textbox, state_display]
            )
            
            msg_textbox.submit(
                handle_send,
                inputs=[msg_textbox, chatbot],
                outputs=[chatbot, msg_textbox, state_display]
            )
            
            clear_btn.click(
                handle_clear,
                outputs=[chatbot, msg_textbox, state_display]
            )
            
            # Display initialization status
            if self.status_message:
                gr.HTML(f"""
                <div style="margin-top: 10px; padding: 10px; background-color: {'#d4edda' if '✅' in self.status_message else '#f8d7da'}; 
                     border-radius: 5px; text-align: center;">
                    {self.status_message}
                </div>
                """)
        
        return interface


def main():
    """Main function to launch the Gradio interface"""
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Warning: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_key_here")
    
    # Create and launch interface
    app = GradioInterface()
    interface = app.create_interface()
    
    print("🚀 Starting Conversational Assistant...")
    print("🔗 Interface will be available at: http://127.0.0.1:7860")
    
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )


if __name__ == "__main__":
    main()