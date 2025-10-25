import yaml
import openai
from typing import List, Dict, Any
from menu_tools import (
    get_menu, get_menu_item, get_menu_categories, get_restaurant_info,
    get_active_campaigns, get_campaigns_for_category, create_order,
    add_item_to_order, get_order_summary, calculate_order_with_campaigns,
    get_serving_areas, get_serving_area, check_delivery_availability, get_delivery_zones
)

# Load configuration
def load_config(config_path: str = "agent_config.yaml") -> Dict[str, Any]:
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)

class RestaurantOrderAgent:
    def __init__(self, config_path: str = "agent_config.yaml"):
        self.config = load_config(config_path)
        self.agent_config = self.config["agent"]
        
        # OpenAI client will use the system environment API key automatically
        
        # Define available tools
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_menu",
                    "description": "Get menu items, optionally filtered by category",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string",
                                "description": "Filter menu by category (optional)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_menu_item",
                    "description": "Get details for a specific menu item by ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "item_id": {
                                "type": "integer",
                                "description": "The menu item ID"
                            }
                        },
                        "required": ["item_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_menu_categories",
                    "description": "Get all available menu categories",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_restaurant_info",
                    "description": "Get restaurant information including contact details, hours, and location",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_active_campaigns",
                    "description": "Get all currently active campaigns and promotions",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_order",
                    "description": "Create a new order for a customer",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "customer_name": {
                                "type": "string",
                                "description": "Customer's name"
                            },
                            "customer_phone": {
                                "type": "string",
                                "description": "Customer's phone number"
                            },
                            "customer_email": {
                                "type": "string",
                                "description": "Customer's email (optional)"
                            }
                        },
                        "required": ["customer_name", "customer_phone"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_item_to_order",
                    "description": "Add an item to an existing order",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID"
                            },
                            "menu_item_id": {
                                "type": "integer",
                                "description": "The menu item ID to add"
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Quantity of the item"
                            },
                            "special_instructions": {
                                "type": "string",
                                "description": "Special instructions for the item (optional)"
                            }
                        },
                        "required": ["order_id", "menu_item_id", "quantity"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_order_summary",
                    "description": "Get complete summary of an order",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID"
                            }
                        },
                        "required": ["order_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "calculate_order_with_campaigns",
                    "description": "Calculate order total with applicable campaigns applied",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID"
                            }
                        },
                        "required": ["order_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_serving_areas",
                    "description": "Get all serving areas, optionally filtered by type",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "area_type": {
                                "type": "string",
                                "description": "Filter by area type: 'delivery', 'pickup', or 'both' (optional)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_delivery_availability",
                    "description": "Check if delivery or pickup is available for a location",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "zip_code": {
                                "type": "string",
                                "description": "ZIP code to check (optional)"
                            },
                            "city": {
                                "type": "string",
                                "description": "City name to check (optional)"
                            },
                            "address": {
                                "type": "string",
                                "description": "Full address to check (optional)"
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_delivery_zones",
                    "description": "Get all delivery zones with details",
                    "parameters": {"type": "object", "properties": {}}
                }
            }
        ]
        
        # Tool function mapping
        self.tool_functions = {
            "get_menu": get_menu,
            "get_menu_item": get_menu_item,
            "get_menu_categories": get_menu_categories,
            "get_restaurant_info": get_restaurant_info,
            "get_active_campaigns": get_active_campaigns,
            "get_campaigns_for_category": get_campaigns_for_category,
            "create_order": create_order,
            "add_item_to_order": add_item_to_order,
            "get_order_summary": get_order_summary,
            "calculate_order_with_campaigns": calculate_order_with_campaigns,
            "get_serving_areas": get_serving_areas,
            "get_serving_area": get_serving_area,
            "check_delivery_availability": check_delivery_availability,
            "get_delivery_zones": get_delivery_zones
        }
    
    def process_message(self, user_message: str, conversation_history: List[Dict] = None) -> str:
        """Process a user message and return the agent's response."""
        
        # Prepare conversation history
        if conversation_history is None:
            conversation_history = []
        
        messages = [
            {"role": "system", "content": self.agent_config["instructions"]},
            *conversation_history,
            {"role": "user", "content": user_message}
        ]
        
        try:
            # Call OpenAI API
            response = openai.chat.completions.create(
                model=self.agent_config["model"],
                messages=messages,
                tools=self.tools,
                tool_choice="auto",
                temperature=self.agent_config.get("model_settings", {}).get("temperature", 0.7),
                max_tokens=self.agent_config.get("model_settings", {}).get("max_tokens", 1000)
            )
            
            message = response.choices[0].message
            
            # Handle tool calls
            if message.tool_calls:
                # Add assistant message to conversation
                conversation_history.append({
                    "role": "assistant", 
                    "content": message.content,
                    "tool_calls": [tc.dict() for tc in message.tool_calls]
                })
                
                # Execute tool calls
                for tool_call in message.tool_calls:
                    print(f"Executing tool: {tool_call.function.name} with args {tool_call.function.arguments}")
                    function_name = tool_call.function.name
                    function_args = eval(tool_call.function.arguments)
                    
                    if function_name in self.tool_functions:
                        result = self.tool_functions[function_name](**function_args)
                        
                        # Add tool result to conversation
                        conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": str(result)
                        })
                
                # Get final response after tool execution
                final_response = openai.chat.completions.create(
                    model=self.agent_config["model"],
                    messages=[
                        {"role": "system", "content": self.agent_config["instructions"]},
                        *conversation_history
                    ],
                    temperature=self.agent_config.get("model_settings", {}).get("temperature", 0.7),
                    max_tokens=self.agent_config.get("model_settings", {}).get("max_tokens", 1000)
                )
                
                return final_response.choices[0].message.content
            
            return message.content
            
        except Exception as e:
            return f"I apologize, but I encountered an error: {str(e)}. Please try again."

def main():
    """Simple command-line interface for testing the agent."""
    print("🍕 Welcome to Bella Vista Restaurant Order Agent!")
    print("Type 'quit' to exit, 'help' for guidance.")
    print("-" * 50)
    
    # Initialize agent (uses system environment OPENAI_API_KEY)
    agent = RestaurantOrderAgent()
    conversation_history = []
    
    while True:
        user_input = input("\nCustomer: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Thank you for visiting Bella Vista Restaurant! Goodbye!")
            break
        
        if user_input.lower() == 'help':
            print("""
Available commands:
- Ask about menu items: "What pizzas do you have?"
- Get restaurant info: "What are your hours?"
- Start an order: "I'd like to place an order"
- Check campaigns: "What promotions are available?"
- Type 'quit' to exit
            """)
            continue
        
        # Get agent response
        response = agent.process_message(user_input, conversation_history)
        print(f"\nAgent: {response}")
        
        # Update conversation history
        conversation_history.append({"role": "user", "content": user_input})
        conversation_history.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()