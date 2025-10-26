"""
Configuration package for the restaurant ordering system.
Contains configuration files and settings management.
"""

import yaml
from typing import Dict, Any
from pathlib import Path

def load_agent_config(config_path: str = None) -> Dict[str, Any]:
    """Load agent configuration from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent / "agent_config.yaml"
    
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)

__all__ = ['load_agent_config']