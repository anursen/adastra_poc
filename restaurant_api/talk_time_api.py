"""
Talk Time API - Provides current talk time information for the agent.
This module creates API endpoints to track and report conversation timing.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime
import json

# Global talk time tracker
class TalkTimeTracker:
    def __init__(self):
        self.conversation_start_time = None
        self.threshold_minutes = 5  # Default threshold
    
    def start_conversation(self, threshold_minutes: int = 5):
        """Start tracking conversation time."""
        self.conversation_start_time = datetime.now()
        self.threshold_minutes = threshold_minutes
    
    def reset_conversation(self):
        """Reset conversation timing."""
        self.conversation_start_time = None
    
    def get_talk_time_seconds(self) -> int:
        """Get current talk time in seconds."""
        if self.conversation_start_time is None:
            return 0
        return int((datetime.now() - self.conversation_start_time).total_seconds())
    
    def get_talk_time_minutes(self) -> float:
        """Get current talk time in minutes."""
        return self.get_talk_time_seconds() / 60.0
    
    def is_approaching_time_limit(self) -> bool:
        """Check if conversation is approaching the time limit (80% of threshold)."""
        return self.get_talk_time_minutes() >= (self.threshold_minutes * 0.8)
    
    def is_over_time_limit(self) -> bool:
        """Check if conversation has exceeded the time limit."""
        return self.get_talk_time_minutes() >= self.threshold_minutes
    
    def get_time_remaining_minutes(self) -> float:
        """Get remaining time in minutes before hitting the threshold."""
        return max(0, self.threshold_minutes - self.get_talk_time_minutes())
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive talk time status."""
        return {
            "talk_time_seconds": self.get_talk_time_seconds(),
            "talk_time_minutes": round(self.get_talk_time_minutes(), 2),
            "threshold_minutes": self.threshold_minutes,
            "time_remaining_minutes": round(self.get_time_remaining_minutes(), 2),
            "is_approaching_limit": self.is_approaching_time_limit(),
            "is_over_limit": self.is_over_time_limit(),
            "conversation_started": self.conversation_start_time is not None,
            "start_time": self.conversation_start_time.isoformat() if self.conversation_start_time else None
        }

# Global instance
talk_time_tracker = TalkTimeTracker()

# Create router for talk time endpoints
talk_time_router = APIRouter(prefix="/talk-time", tags=["Talk Time"])

@talk_time_router.post("/start")
async def start_conversation(threshold_minutes: int = 5):
    """Start tracking conversation time with specified threshold."""
    talk_time_tracker.start_conversation(threshold_minutes)
    return {
        "message": "Conversation timing started",
        "threshold_minutes": threshold_minutes,
        "start_time": talk_time_tracker.conversation_start_time.isoformat()
    }

@talk_time_router.post("/reset")
async def reset_conversation():
    """Reset conversation timing."""
    talk_time_tracker.reset_conversation()
    return {"message": "Conversation timing reset"}

@talk_time_router.get("/status")
async def get_talk_time_status():
    """Get current talk time status."""
    return talk_time_tracker.get_status()

@talk_time_router.get("/")
async def get_current_talk_time():
    """Get current talk time in minutes (simple endpoint)."""
    return {
        "talk_time_minutes": talk_time_tracker.get_talk_time_minutes(),
        "is_active": talk_time_tracker.conversation_start_time is not None
    }