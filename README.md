# Adastra POC - Telephone Restaurant Ordering System

A proof-of-concept system for an AI-powered telephone agent that takes restaurant orders from customers over the phone. Features intelligent conversation timing to manage call duration and optimize customer service efficiency.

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
│   ├── talk_time_adapter.py # Talk time tracking adapter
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
- **Talk time tracking API** - Real-time conversation timing endpoints

### 3. **API Adapters** (`api_adapters/`)

Bridge layer that:

- Adapts restaurant API responses for the AI agent
- Provides clean, consistent interface to the agent
- Handles API-specific details and error handling
- **Talk time management** - Bridges conversation timing between API and agent
- Exposes functionality through `agent_tools.py`

### 4. **AI Agent** (`agent/`)

OpenAI-powered conversational agent that:

- Handles natural language telephone conversations
- Takes customer orders through voice interaction
- Manages order workflow and customer service
- **Intelligent conversation timing** - Monitors talk time and adjusts behavior to maintain efficiency

### 5. **Configuration** (`config/`)

Centralized configuration management for:

- AI agent settings (OpenAI API keys, prompts)
- **Talk time thresholds** - Configurable conversation time limits
- System-wide settings

## Key Benefits of This Structure

1. **Separation of Concerns**: Each directory has a clear, single responsibility
2. **Modularity**: Components can be developed and tested independently
3. **Flexibility**: Easy to swap different restaurant APIs or AI providers
4. **Maintainability**: Clean interfaces between components
5. **Scalability**: Structure supports adding new features and services

## 🕒 Talk Time Tracking Feature

The system includes intelligent conversation timing to manage call duration and optimize customer service efficiency:

### Key Capabilities

- **Real-time Monitoring**: Tracks conversation duration from first customer message
- **Dynamic Behavior**: Agent automatically adjusts conversation style based on elapsed time
- **Configurable Thresholds**: Set maximum call duration (default: 5 minutes)
- **API Integration**: REST endpoints for external monitoring and analytics

### How It Works

1. **Normal Mode** (0-80% of threshold): Full conversation experience with complete menu exploration
2. **Efficiency Mode** (80-100% of threshold): Agent focuses on essential order details, speeds up interaction
3. **Wrap-up Mode** (100%+ of threshold): Immediate completion priority, polite but efficient closure

### Configuration

```yaml
# config/agent_config.yaml
agent:
  talk_time_threshold_minutes: 5 # Adjust based on business needs
```

### API Endpoints

- `GET /talk-time/status` - Current conversation status and timing
- `POST /talk-time/start` - Start/restart conversation timing
- `POST /talk-time/reset` - Reset conversation timer

### Benefits

- **Cost Control**: Reduces average call duration through intelligent prompting
- **Customer Experience**: Maintains service quality while respecting time limits
- **Call Center Efficiency**: Automated conversation management
- **Business Intelligence**: Time tracking data for analytics and optimization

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
   ./start.sh
   ```

4. **Test talk time tracking** (optional):
   ```bash
   uv run python demo_talk_time.py
   ```

This will start both the restaurant API server and the AI agent in interactive mode.

## Usage

- The restaurant API runs at `http://localhost:8000`
- API documentation is available at `http://localhost:8000/docs`
- The AI agent runs in CLI mode for testing telephone interactions
- **Talk time indicators** appear when approaching or exceeding time limits: `[Talk Time: X.Xmin / Ymin]`
- **Time-aware behavior**: Agent automatically adjusts conversation style based on elapsed time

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


## Pizza Ordering MVP (TR/EN/NL)

This app now includes a minimal pizza ordering flow implemented with two agents and a few tools. Existing demo usage remains the same; this section documents the ordering features.

- Agents
  - `TriageAgent`: Detects the conversation language from the first user utterance (Turkish/English/Dutch), locks it for the session, reprompts briefly on silence/small talk, and hands off to OrderAgent when the user intends to “order” (`sipariş/vermek/order/bestellen`).
  - `OrderAgent`: Gathers pizza items and quantities, a single size for all pizzas, optional drinks, then reads a summary and asks for confirmation. All writes go through the Order State tools.

- Canonical Menu
  - Pizzas: Margherita, Pepperoni, Vegan Margherita, BBQ Meat Lovers, Caprese
  - Drinks: Coca-Cola 330ml, Coca-Cola Zero 330ml, Fanta 330ml, Red Bull, Spa Blauw
  - Sizes: 25cm, 30cm, 35cm

- Tools
  - Inventory
    - `inventory_list_pizzas()`
    - `inventory_list_drinks()`
    - `inventory_normalize_item(text)` — naive alias normalization for pizzas/drinks
  - Order State (process-global MVP store)
    - `order_state_clear()` — reset state on first turn after handoff
    - `order_state_add_item(product_name, quantity)`
    - `order_state_set_size_for_all(size)` — accepts `25`, `30`, `35` or `25cm/30cm/35cm`
    - `order_state_add_drink(product_name, quantity)`
    - `order_state_summary()` — returns items, drinks, size_all, total
    - `order_state_confirm()` — returns a generated `order_id`

- Short Prompts (multi-lingual)
  - Triage (first line):
    - TR: “Merhaba! Sipariş vermek ister misiniz?”
    - EN: “Hi! Would you like to place an order?”
    - NL: “Hoi! Wilt u een bestelling plaatsen?”
  - Order steps:
    - Product+Qty: TR “Hangi pizzalar ve kaç adet?” | EN “Which pizzas and how many?” | NL “Welke pizza’s en hoeveel?”
    - Size: TR “Hepsi için boyut? 25, 30 veya 35 cm.” | EN “Size for all? 25, 30 or 35 cm.” | NL “Maat voor alle pizza’s? 25, 30 of 35 cm.”
    - Drink: TR “İçecek ister misiniz?” | EN “Any drinks?” | NL “Wilt u drankjes?”
    - Summary/Confirm: TR “Özet: {summary}. Onaylıyor musunuz?” | EN “Summary: {summary}. Confirm?” | NL “Samenvatting: {summary}. Bevestigen?”

- Expected Test Flow
  - User: “Merhaba, bir sipariş verecektim.” → Triage detects TR and hands off to Order.
  - Order: “Hangi pizzalar ve kaç adet?”
  - User: “2 pepperoni, 1 margherita.” → add items
  - Order: “Hepsi için boyut? 25, 30 veya 35 cm.”
  - User: “30.” → set size for all (30cm)
  - Order: “İçecek ister misiniz?”
  - User: “2 kola zero.” → add drinks
  - Order: “Özet: … Toplam: €… Onaylıyor musunuz?” → confirm
  - User: “Evet.” → confirm; returns `order_id`

- Notes
  - State is maintained in a simple process-global dictionary for MVP simplicity. For multi-session usage, scope order state by session/thread.
  - Normalization is alias-based and intentionally naive; replace with fuzzy matching as needed.
