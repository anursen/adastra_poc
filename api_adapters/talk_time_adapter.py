"""
Talk Time Adapter - Interface for talk time tracking via API.
"""

import requests
from typing import Dict, Any


class TalkTimeAdapter:
    """Adapter for talk time tracking API calls."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url
    
    def start_conversation(self, threshold_minutes: int = 5) -> Dict[str, Any]:
        """Start tracking conversation time."""
        try:
            response = requests.post(
                f"{self.api_base_url}/talk-time/start",
                params={"threshold_minutes": threshold_minutes}
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to start conversation timing: {str(e)}"}
    
    def reset_conversation(self) -> Dict[str, Any]:
        """Reset conversation timing."""
        try:
            response = requests.post(f"{self.api_base_url}/talk-time/reset")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to reset conversation timing: {str(e)}"}
    
    def get_talk_time_status(self) -> Dict[str, Any]:
        """Get comprehensive talk time status."""
        try:
            response = requests.get(f"{self.api_base_url}/talk-time/status")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to get talk time status: {str(e)}"}
    
    def get_current_talk_time(self) -> Dict[str, Any]:
        """Get current talk time in minutes."""
        try:
            response = requests.get(f"{self.api_base_url}/talk-time/")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to get current talk time: {str(e)}"}


# Global instance
talk_time_adapter = TalkTimeAdapter()

# Convenience functions for agent tools
def start_conversation_timing(threshold_minutes: int = 5) -> Dict[str, Any]:
    """Start tracking conversation time with specified threshold."""
    return talk_time_adapter.start_conversation(threshold_minutes)

def reset_conversation_timing() -> Dict[str, Any]:
    """Reset conversation timing."""
    return talk_time_adapter.reset_conversation()

def get_talk_time_status() -> Dict[str, Any]:
    """Get comprehensive talk time status."""
    return talk_time_adapter.get_talk_time_status()

def get_current_talk_time() -> Dict[str, Any]:
    """Get current talk time in minutes."""
    return talk_time_adapter.get_current_talk_time()