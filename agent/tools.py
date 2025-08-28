import json
import os
from datetime import datetime
from typing import Optional, Dict, Any, Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool


class MeetingRequest(BaseModel):
    """Schema for meeting scheduling request"""
    title: str = Field(description="Title or subject of the meeting")
    date: str = Field(description="Date of the meeting in YYYY-MM-DD format")
    time: str = Field(description="Time of the meeting in HH:MM format")
    participant: Optional[str] = Field(default=None, description="Participant name or email")
    description: Optional[str] = Field(default=None, description="Additional meeting details")


class EmailRequest(BaseModel):
    """Schema for email composition request"""
    recipient: str = Field(description="Email address of the recipient")
    subject: Optional[str] = Field(default="No Subject", description="Email subject line")
    body: str = Field(description="Email body content")


class ConfirmationRequest(BaseModel):
    """Schema for confirmation request"""
    action_description: str = Field(description="Description of the action to confirm")


class MeetingSchedulerTool(BaseTool):
    """Tool for scheduling meetings"""
    name: str = "schedule_meeting"
    description: str = """
    Schedule a meeting by providing the meeting details.
    Use this tool when the user wants to book, schedule, or set up a meeting.
    The tool requires: title, date (YYYY-MM-DD), and time (HH:MM).
    Optionally include participant and description.
    """
    args_schema: Type[BaseModel] = MeetingRequest
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._outbox_dir = "/mnt/d/person/Ai Assestement/outbox"
        os.makedirs(self._outbox_dir, exist_ok=True)

    def _run(self, title: str, date: str, time: str, participant: Optional[str] = None, 
             description: Optional[str] = None) -> str:
        """Schedule a meeting and save to JSON file"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            meeting_data = {
                "type": "meeting",
                "title": title,
                "date": date,
                "time": time,
                "participant": participant,
                "description": description,
                "created_at": timestamp,
                "status": "scheduled"
            }
            
            filename = f"meeting_{timestamp}.json"
            filepath = os.path.join(self._outbox_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(meeting_data, f, indent=2)
            
            participant_text = f" with {participant}" if participant else ""
            return f"Meeting '{title}' scheduled for {date} at {time}{participant_text}. Saved to {filename}"
            
        except Exception as e:
            return f"Error scheduling meeting: {str(e)}"


class EmailComposerTool(BaseTool):
    """Tool for composing and sending emails"""
    name: str = "send_email"
    description: str = """
    Compose and send an email by providing recipient, subject, and body.
    Use this tool when the user wants to send, compose, or write an email.
    The tool requires: recipient (email address) and body (message content).
    Subject is optional and defaults to 'No Subject'.
    """
    args_schema: Type[BaseModel] = EmailRequest
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._outbox_dir = "/mnt/d/person/Ai Assestement/outbox"
        os.makedirs(self._outbox_dir, exist_ok=True)

    def _run(self, recipient: str, body: str, subject: Optional[str] = "No Subject") -> str:
        """Compose an email and save to JSON file"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            email_data = {
                "type": "email",
                "recipient": recipient,
                "subject": subject,
                "body": body.replace('\\n\\n', ' ').replace('\\n', ' '),
                "created_at": timestamp,
                "status": "sent"
            }
            
            filename = f"email_{timestamp}.json"
            filepath = os.path.join(self._outbox_dir, filename)
            
            with open(filepath, 'w') as f:
                json.dump(email_data, f, indent=2)
            
            return f"Email sent to {recipient} with subject '{subject}'. Saved to {filename}"
            
        except Exception as e:
            return f"Error sending email: {str(e)}"


class ConfirmationTool(BaseTool):
    """Tool for handling confirmations"""
    name: str = "ask_confirmation"
    description: str = """
    Ask for user confirmation before executing an action.
    Use this tool when you need to confirm an action with the user.
    """
    args_schema: Type[BaseModel] = ConfirmationRequest
    
    def _run(self, action_description: str) -> str:
        """Ask for confirmation"""
        return f"{action_description}\n\nPlease confirm: would you like me to proceed? (yes/no)"


def get_available_tools():
    """Return list of available tools"""
    return [
        MeetingSchedulerTool(),
        EmailComposerTool(),
        ConfirmationTool()
    ]