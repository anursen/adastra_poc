# Restaurant Order Agent

A simple OpenAI-powered agent that helps customers browse the menu and place orders at Bella Vista Restaurant.

## Features

- **Menu Browsing**: Get menu items by category, view details, and check availability
- **Restaurant Information**: Access contact details, hours, and restaurant information
- **Campaign Management**: Check active promotions and applicable discounts
- **Order Taking**: Create orders, add items, and calculate totals with discounts
- **Conversational Interface**: Natural language interaction for order taking

## Quick Start

### 1. Start the Menu API

First, make sure your menu API is running:

```bash
# In the main directory
uv run python menu/menu_api.py
```

The API should be available at `http://localhost:8000`

### 2. OpenAI API Key

The agent automatically uses the OpenAI API key from your system environment. Make sure `OPENAI_API_KEY` is set if you want to use the full conversational features.

### 3. Run the Demo

```bash
# Run the demo script
python demo_agent.py

# Or run the agent directly
cd agent
python order_agent.py
```

## Configuration

The agent behavior is controlled by `agent/agent_config.yaml`:

```yaml
agent:
  name: "Restaurant Order Agent"
  instructions: |
    You are a friendly restaurant order-taking agent...
  model: "gpt-4"
  model_settings:
    temperature: 0.7
    max_tokens: 1000
```

You can modify the instructions, model, and settings to customize the agent's behavior.

## Agent Tools

The agent has access to these tools:

- `get_menu(category?)` - Browse menu items
- `get_menu_item(item_id)` - Get specific item details
- `get_menu_categories()` - List all categories
- `get_restaurant_info()` - Restaurant details
- `get_active_campaigns()` - Current promotions
- `create_order(name, phone, email?)` - Start new order
- `add_item_to_order(order_id, item_id, quantity)` - Add items
- `get_order_summary(order_id)` - View order details
- `calculate_order_with_campaigns(order_id)` - Apply discounts

## Example Conversation

```
Customer: Hi, what pizzas do you have?

Agent: I'd be happy to show you our pizza options! Let me get our current pizza menu for you.

We have these delicious pizzas available:
1. Margherita Pizza - $12.99
   Classic pizza with tomato sauce, mozzarella, and fresh basil

Would you like to know more about any specific pizza or see other menu categories?

Customer: I'll take 2 Margherita pizzas. My name is John and my phone is 555-1234.

Agent: Perfect! I'll create an order for you and add 2 Margherita pizzas.

Order ORD0001 created for John
Added 2x Margherita Pizza to your order

Your current order total is $25.98. Let me check for any applicable promotions...
```

## File Structure

```
agent/
├── agent_config.yaml      # Agent configuration and prompts
├── order_agent.py         # Main agent implementation
├── menu_tools.py          # Tools that call menu API endpoints
└── order_management.py    # Order data structures

demo_agent.py              # Demo script
```

## Customization

### Modify Agent Behavior

Edit `agent/agent_config.yaml` to change:

- Instructions/prompts
- Model selection (gpt-4, gpt-3.5-turbo)
- Temperature and other model settings

### Add New Tools

In `menu_tools.py`, add new functions and register them in `order_agent.py`'s tools list.

### Extend Order Management

Modify `order_management.py` to add features like:

- Delivery addresses
- Payment processing
- Order status tracking
- Customer preferences

## Dependencies

- `openai` - OpenAI API client
- `pyyaml` - YAML configuration parsing
- `requests` - HTTP requests to menu API
- `fastapi` - Menu API framework

## Notes

- The agent requires the menu API to be running locally
- Orders are stored in memory (restart clears orders)
- For production use, implement persistent storage
- Add authentication and error handling as needed
