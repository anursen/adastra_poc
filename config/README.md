# Configuration

This directory contains configuration files for the restaurant ordering system.

## Files:

- `agent_config.yaml` - Configuration for the AI agent (OpenAI settings, prompts, etc.)
- `__init__.py` - Configuration loading utilities

## Usage:

```python
from config import load_agent_config

config = load_agent_config()
agent_config = config["agent"]
```
