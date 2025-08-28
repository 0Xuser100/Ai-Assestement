from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import BaseMessage
from typing import Dict, Any, List


class ConversationMemory:
    """Manages conversation memory and context"""
    
    def __init__(self):
        self.memory = MemorySaver()
        self.conversation_states = {}
    
    def get_checkpointer(self):
        """Get the memory checkpointer for LangGraph"""
        return self.memory
    
    def get_thread_config(self, thread_id: str = "default") -> Dict[str, Any]:
        """Get configuration for a conversation thread"""
        return {"configurable": {"thread_id": thread_id}}
    
    def get_conversation_state(self, thread_id: str = "default") -> Dict[str, Any]:
        """Get the current conversation state for a thread"""
        return self.conversation_states.get(thread_id, {
            "pending_action": None,
            "awaiting_confirmation": False,
            "extracted_entities": {},
            "last_intent": None
        })
    
    def update_conversation_state(self, thread_id: str, state_updates: Dict[str, Any]):
        """Update conversation state for a thread"""
        if thread_id not in self.conversation_states:
            self.conversation_states[thread_id] = {
                "pending_action": None,
                "awaiting_confirmation": False,
                "extracted_entities": {},
                "last_intent": None
            }
        
        self.conversation_states[thread_id].update(state_updates)
    
    def clear_conversation_state(self, thread_id: str = "default"):
        """Clear conversation state for a thread"""
        if thread_id in self.conversation_states:
            del self.conversation_states[thread_id]


def setup_memory() -> ConversationMemory:
    """Set up and return conversation memory instance"""
    return ConversationMemory()