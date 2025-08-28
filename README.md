# 🤖 LangChain Conversational Assistant

A sophisticated conversational assistant built with **LangChain**, **OpenAI GPT-4**, and **Gradio** that intelligently handles meeting scheduling and email composition through natural language interaction.

## ✨ Features

### 🧠 **Intelligent LLM-Powered Processing**
- **No Hard-Coding**: Uses OpenAI GPT-4 for natural language understanding
- **Smart Intent Recognition**: Automatically classifies user intents using LLM reasoning
- **Flexible Entity Extraction**: Extracts meeting and email details using function calling
- **Natural Language Parsing**: Understands dates like "tomorrow", "next Friday", "3pm"

### 🛠️ **Advanced Architecture**
- **LangChain Framework**: Built on the latest LangChain and LangGraph
- **Tool Integration**: Custom tools for meeting scheduling and email composition
- **Memory Management**: Maintains conversation context across interactions
- **Streaming Responses**: Real-time response generation
- **ReAct Pattern**: Reasoning and acting capabilities

### 💬 **Conversational Capabilities**
- **Multi-turn Conversations**: Remembers context and previous interactions
- **Missing Information Collection**: Intelligently asks for missing details
- **Confirmation Flow**: Always confirms actions before execution
- **Error Handling**: Graceful error handling and user feedback

### 🎯 **Supported Actions**
1. **Meeting Scheduling** 📅
   - Extract title, date, time, participants
   - Flexible date/time recognition
   - Confirmation before booking

2. **Email Composition** 📧
   - Extract recipient, subject, body
   - Support for multiple recipients
   - Draft confirmation before sending

3. **Natural Conversation** 💭
   - Friendly chitchat and help requests
   - Context-aware responses
   - Helpful suggestions

## 🚀 Quick Start

### 1. **Prerequisites**
- Python 3.8 or higher
- OpenAI API key

### 2. **Installation**

```bash
# Clone or download the project
cd conversational-assistant

# Install dependencies
pip install -r requirements.txt
```

### 3. **Environment Setup**

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here  # Optional, for debugging
```

### 4. **Run the Application**

```bash
python main.py
```

The interface will be available at: **http://127.0.0.1:7860**

## 💻 Usage Examples

### 📅 **Meeting Scheduling**
```
User: "Book a meeting with Sarah tomorrow at 3pm"
Assistant: "I'll help you schedule a meeting with Sarah for tomorrow at 3pm. Let me confirm the details..."

User: "Schedule a team sync for next Friday morning"
Assistant: "I'd be happy to schedule a team sync for next Friday morning. What time would work best?"

User: "Meeting with the client about project review on Monday at 2:30"
Assistant: "I'll schedule a meeting titled 'Meeting with the client about project review' for Monday at 2:30 PM. Should I proceed?"
```

### 📧 **Email Composition**
```
User: "Send an email to john@company.com saying the project is delayed"
Assistant: "I'll compose an email to john@company.com with the message about the project delay. Would you like me to send this email?"

User: "Email the team about tomorrow's meeting cancellation"
Assistant: "I can help you email the team about the meeting cancellation. What's the team's email address?"
```

### 💭 **Natural Conversation**
```
User: "Hello! What can you do?"
Assistant: "Hi there! I'm your conversational assistant. I can help you:
- Schedule meetings and appointments
- Compose and send emails
- Have natural conversations
Just tell me what you'd like to do!"
```

## 🏗️ Architecture Overview

```
conversational-assistant/
├── main.py                 # Gradio interface and main application
├── agent/
│   ├── __init__.py        # Package initialization
│   ├── agent.py           # Main LangChain agent with OpenAI integration
│   ├── tools.py           # Custom tools (meeting, email)
│   └── memory.py          # Conversation memory management
├── outbox/                # Directory for executed actions (JSON files)
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

### 🔧 **Core Components**

1. **ConversationalAgent** (`agent/agent.py`)
   - OpenAI GPT-4 integration with function calling
   - LangGraph ReAct agent setup
   - Streaming and non-streaming response handling

2. **Custom Tools** (`agent/tools.py`)
   - `MeetingSchedulerTool`: Handles meeting scheduling
   - `EmailComposerTool`: Handles email composition
   - Pydantic schemas for structured data extraction

3. **Memory Management** (`agent/memory.py`)
   - Thread-based conversation management
   - Context persistence across interactions
   - State tracking for complex workflows

4. **Gradio Interface** (`main.py`)
   - Clean, responsive chat interface
   - Real-time state display
   - Error handling and user feedback

## 📋 **Dependencies**

```txt
langchain>=0.2.0          # Core LangChain framework
langchain-openai>=0.1.0   # OpenAI integration
langgraph>=0.1.0          # Graph-based agent workflows
langchain-community>=0.2.0 # Additional LangChain tools
gradio>=4.0.0             # Web interface
python-dotenv>=1.0.0      # Environment variable management
pydantic>=2.0.0           # Data validation
openai>=1.0.0             # OpenAI API client
python-dateutil>=2.8.0    # Date parsing utilities
```

## 🎮 **Advanced Usage**

### **Conversation Flow Examples**

**Complex Meeting Scheduling:**
```
User: "I need to schedule a meeting"
Assistant: "I'd be happy to help you schedule a meeting. What's the meeting about?"
User: "Project review with the development team"
Assistant: "Great! When would you like to schedule the project review with the development team?"
User: "Next Tuesday at 10am"
Assistant: "Perfect! I'll schedule 'Project review with the development team' for next Tuesday at 10:00 AM. Should I proceed with booking this meeting?"
User: "Yes, please"
Assistant: "✅ Meeting 'Project review with the development team' scheduled for 2024-01-16 at 10:00. Saved to meeting_20240115_143022.json"
```

**Email with Corrections:**
```
User: "Email sara@company.com about the meeting"
Assistant: "I can help you email sara@company.com about the meeting. What would you like to say?"
User: "Tell her it's moved to 3pm tomorrow"
Assistant: "I'll send an email to sara@company.com saying 'Tell her it's moved to 3pm tomorrow'. Would you like me to send this email?"
User: "Actually, make it more professional"
Assistant: "Of course! How would you like me to rephrase the message?"
User: "Dear Sara, I wanted to inform you that tomorrow's meeting has been rescheduled to 3pm."
Assistant: "Perfect! I'll send an email to sara@company.com with the message: 'Dear Sara, I wanted to inform you that tomorrow's meeting has been rescheduled to 3pm.' Should I proceed?"
```

### **Output Files**

Actions are saved as JSON files in the `outbox/` directory:

**Meeting JSON Example:**
```json
{
  "type": "meeting",
  "title": "Project review with development team",
  "date": "2025-8-30",
  "time": "10:00",
  "participant": "development team",
  "description": null,
  "created_at": "2025-08-28 16:12:55",
  "status": "scheduled"
}
```

**Email JSON Example:**
```json
{
  "type": "email",
  "recipient": "sara@company.com",
  "subject": "Meeting Update",
  "body": "Dear Sara, I wanted to inform you that tomorrow's meeting has been rescheduled to 3pm.",
  "created_at": "2025-08-28 16:12:55",
  "status": "sent"
}
```

## 🔧 **Configuration**

### **Environment Variables**
- `OPENAI_API_KEY`: Required - Your OpenAI API key
- `LANGCHAIN_TRACING_V2`: Optional - Enable LangSmith tracing
- `LANGCHAIN_API_KEY`: Optional - LangSmith API key for debugging

### **Model Configuration**
You can modify the model settings in `agent/agent.py`:

```python
# Change model or temperature
self.llm = ChatOpenAI(
    model="gpt-4",  # or "gpt-3.5-turbo" for faster/cheaper responses
    temperature=0.1,  # Lower for more deterministic responses
    openai_api_key=self.api_key,
    streaming=True
)
```

## 🐛 **Troubleshooting**

### **Common Issues**

1. **"OPENAI_API_KEY not found"**
   - Make sure you created a `.env` file with your API key
   - Verify the API key is correct and has sufficient credits

2. **"Agent not initialized"**
   - Check your internet connection
   - Verify your OpenAI API key is valid
   - Ensure all dependencies are installed

3. **"Error scheduling meeting/sending email"**
   - Check that the `outbox/` directory exists
   - Verify file permissions for writing

### **Debug Mode**
Enable LangSmith tracing for detailed debugging:
```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
```

## 🤝 **Contributing**

This project demonstrates modern conversational AI architecture using:
- **LangChain** for agent orchestration
- **OpenAI Function Calling** for structured extraction
- **LangGraph** for complex workflows
- **Gradio** for user interface

Feel free to extend the functionality by:
- Adding new custom tools
- Implementing additional confirmation patterns
- Enhancing the UI with more features
- Adding support for other LLM providers

## 📄 **License**

This project is for educational and demonstration purposes. Please ensure you comply with OpenAI's usage policies when using their API.

---

**Built with ❤️ using LangChain, OpenAI GPT-4, and Gradio**