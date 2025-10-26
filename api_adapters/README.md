# API Adapters

This directory contains adapter classes that bridge the restaurant API with the AI agent tools.

## Structure:

- `menu_adapter.py` - Adapter for menu-related API calls
- `order_adapter.py` - Adapter for order management operations
- `delivery_adapter.py` - Adapter for delivery and serving area operations
- `agent_tools.py` - Functions that expose adapter functionality to the AI agent
- `__init__.py` - Package initialization

## Purpose:

The adapters provide a clean separation between:

1. The restaurant API (in `restaurant_api/`)
2. The AI agent logic (in `agent/`)

This allows for:

- Easy swapping of different restaurant APIs
- Consistent interface for the AI agent
- Better testing and maintenance
- Abstraction of API-specific details

## Usage:

The AI agent imports tools from `agent_tools.py`, which internally use the appropriate adapters to make API calls.
