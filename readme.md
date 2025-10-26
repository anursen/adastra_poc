# Adastra POC - Telephone Restaurant Ordering System

A proof-of-concept system for an AI-powered telephone agent that takes restaurant orders from customers over the phone.

## Project Structure

```
adastra_poc/
├── main.py                 # Main entry point
├── pyproject.toml         # Project dependencies
├── start.sh              # Start script
│
├── models/               # Data classes and schemas
│   ├── order_models.py   # Order, Customer, OrderItem classes
│   ├── order_manager.py  # Order management logic
│   └── __init__.py
│
├── agent/                # AI telephone agent
│   ├── order_agent.py    # Main AI agent logic
│   ├── README.md
│   └── sample.md
│
├── restaurant_api/       # Sample restaurant API
│   ├── menu_api.py       # FastAPI restaurant API
│   ├── README.md
│   └── __init__.py
│
├── api_adapters/         # Bridge between API and agent
│   ├── menu_adapter.py   # Menu API adapter
│   ├── order_adapter.py  # Order management adapter
│   ├── delivery_adapter.py # Delivery/serving area adapter
│   ├── agent_tools.py    # Tools exposed to AI agent
│   ├── README.md
│   └── __init__.py
│
└── config/               # Configuration files
    ├── agent_config.yaml # AI agent configuration
    ├── README.md
    └── __init__.py
```

## Architecture

### 1. **Models** (`models/`)

Contains data classes and business logic for:

- Order management (Order, OrderItem, CustomerInfo)
- Order state management (OrderManager)

### 2. **Restaurant API** (`restaurant_api/`)

Sample restaurant API built with FastAPI that provides:

- Menu browsing and item details
- Restaurant information
- Campaign and promotion management
- Delivery zone validation

### 3. **API Adapters** (`api_adapters/`)

Bridge layer that:

- Adapts restaurant API responses for the AI agent
- Provides clean, consistent interface to the agent
- Handles API-specific details and error handling
- Exposes functionality through `agent_tools.py`

### 4. **AI Agent** (`agent/`)

OpenAI-powered conversational agent that:

- Handles natural language telephone conversations
- Takes customer orders through voice interaction
- Manages order workflow and customer service

### 5. **Configuration** (`config/`)

Centralized configuration management for:

- AI agent settings (OpenAI API keys, prompts)
- System-wide settings

## Key Benefits of This Structure

1. **Separation of Concerns**: Each directory has a clear, single responsibility
2. **Modularity**: Components can be developed and tested independently
3. **Flexibility**: Easy to swap different restaurant APIs or AI providers
4. **Maintainability**: Clean interfaces between components
5. **Scalability**: Structure supports adding new features and services

## Getting Started

1. **Install dependencies**:

   ```bash
   pip install -e .
   ```

2. **Set up OpenAI API key**:

   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

3. **Run the system**:
   ```bash
   python main.py
   ```

This will start both the restaurant API server and the AI agent in interactive mode.

## Usage

- The restaurant API runs at `http://localhost:8000`
- API documentation is available at `http://localhost:8000/docs`
- The AI agent runs in CLI mode for testing telephone interactions

## Migration from Previous Structure

The project has been restructured for better organization:

**Previous Structure:**

```
├── menu/menu_api.py
├── agent/order_management.py
├── agent/menu_tools.py
└── agent/agent_config.yaml
```

**New Structure:**

- Data models moved to `models/`
- API moved to `restaurant_api/`
- API bridge layer in `api_adapters/`
- Configuration centralized in `config/`
- Agent logic cleaned up in `agent/`

This provides better separation of concerns and makes the codebase more maintainable for a telephone ordering system.
