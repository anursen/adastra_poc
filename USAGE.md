# How to Use start.sh

The `start.sh` script is designed to start the complete telephone ordering system using UV package manager.

## Prerequisites

1. **UV Package Manager**: Install if not already installed

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **OpenAI API Key** (optional but recommended for AI agent):
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

## Running the System

Simply run the start script from the project root:

```bash
./start.sh
```

## What the Script Does

1. **Dependency Management**: Uses `uv sync` to install/update all dependencies
2. **Restaurant API**: Starts the FastAPI server on http://localhost:8000
3. **Order Agent**: Launches the interactive AI agent for taking telephone orders

## Using the System

### Restaurant API

- **URL**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Order Agent (Interactive Mode)

Once the script runs, you'll see:

```
Customer:
```

You can now simulate telephone conversations by typing customer messages:

**Example conversation:**

```
Customer: Hi, I'd like to place an order for delivery
Agent: Hello! I'd be happy to help you place a delivery order. May I start by getting your name and phone number?

Customer: My name is John Smith and my phone is 555-123-4567
Agent: Thank you, John! I have your information. What would you like to order today?

Customer: I'd like 2 large pepperoni pizzas
Agent: Excellent choice! I've added 2 large pepperoni pizzas to your order...
```

### Exiting the System

- Type `quit`, `exit`, or `bye` in the customer prompt
- Or press `Ctrl+C` to exit
- The script will automatically clean up background processes

## Troubleshooting

### Port 8000 Already in Use

If you get an "address already in use" error:

```bash
# Kill any process using port 8000
lsof -ti:8000 | xargs kill -9
```

### Missing Dependencies

The script automatically installs dependencies with `uv sync`. If there are issues:

```bash
# Manually sync dependencies
uv sync

# Or reinstall everything
rm -rf .venv uv.lock
uv sync
```

### OpenAI API Issues

If the AI agent doesn't work properly:

1. Make sure your OpenAI API key is set
2. Check that you have sufficient API credits
3. Verify the key is valid

## Features Available

The telephone ordering system supports:

- **Menu browsing** by category
- **Item details** and pricing
- **Order creation** and management
- **Customer information** collection
- **Delivery address** validation
- **Campaign/discount** application
- **Order finalization** and confirmation

The AI agent can handle natural language conversations and will guide customers through the complete ordering process!
