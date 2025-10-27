import yaml
import openai
from typing import List, Dict, Any
from pathlib import Path
import sys
from datetime import datetime, timedelta

# Add parent directory to path to import from other packages
sys.path.append(str(Path(__file__).parent.parent))

from api_adapters.agent_tools import (
    get_menu, get_menu_item, get_menu_categories, get_restaurant_info,
    get_active_campaigns, get_campaigns_for_category, create_order,
    add_item_to_order, get_order_summary, calculate_order_with_campaigns,
    get_serving_areas, get_serving_area, check_delivery_availability, get_delivery_zones,
    validate_delivery_address, update_order_delivery_info, update_customer_contact_info,
    finalize_order, start_conversation_timing, reset_conversation_timing,
    get_talk_time_status, get_current_talk_time
)

# Load configuration
def load_config(config_path: str = None) -> Dict[str, Any]:
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "agent_config.yaml"
    with open(config_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

class RestaurantOrderAgent:
    def __init__(self, config_path: str = None):
        self.config = load_config(config_path)
        self.agent_config = self.config["agent"]
        
        # Talk time tracking
        self.conversation_start_time = None
        self.talk_time_threshold = self.agent_config.get("talk_time_threshold_minutes", 5)  # Default 5 minutes
        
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
                    "description": "Create a new order for a customer. USAGE TIPS: Only include customer_email if customer provides it. Examples: create_order(customer_name='John Smith', customer_phone='555-1234') - note email omitted when not provided.",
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
                                "description": "Customer's email (OPTIONAL - omit parameter entirely if not provided by customer)"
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
                    "description": "Add an item to an existing order. USAGE TIPS: Only include special_instructions if customer provides specific requests. Examples: add_item_to_order(order_id='ORD0001', menu_item_id=1, quantity=2) - note special_instructions omitted when not needed.",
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
                                "description": "Special instructions for the item (OPTIONAL - omit parameter entirely if customer doesn't provide special requests)"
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
            },
            {
                "type": "function",
                "function": {
                    "name": "validate_delivery_address",
                    "description": "Check if delivery is available to a specific address and get delivery details",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "zip_code": {
                                "type": "string",
                                "description": "ZIP code for delivery validation"
                            },
                            "address": {
                                "type": "string",
                                "description": "Full delivery address"
                            },
                            "city": {
                                "type": "string",
                                "description": "City name (optional)"
                            }
                        },
                        "required": ["zip_code", "address"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_customer_contact_info",
                    "description": "Update customer name, phone, and email for an existing order",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID"
                            },
                            "customer_name": {
                                "type": "string",
                                "description": "Customer's full name"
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
                        "required": ["order_id", "customer_name", "customer_phone"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_order_delivery_info",
                    "description": "Update order with validated delivery information. USAGE TIPS: Only include parameters you have values for. If city is unknown, omit it completely. Examples: update_order_delivery_info(order_id='ORD0001', delivery_address='123 Main St', zip_code='94102', order_type='delivery') - note city is omitted when unknown.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID"
                            },
                            "delivery_address": {
                                "type": "string",
                                "description": "Full delivery address"
                            },
                            "zip_code": {
                                "type": "string",
                                "description": "ZIP code"
                            },
                            "city": {
                                "type": "string",
                                "description": "City name (OPTIONAL - omit parameter entirely if not provided by customer)"
                            },
                            "order_type": {
                                "type": "string",
                                "description": "Order type: 'delivery' or 'pickup'"
                            }
                        },
                        "required": ["order_id", "delivery_address", "zip_code", "order_type"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "finalize_order",
                    "description": "Finalize the order after all information is collected and validated",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID to finalize"
                            }
                        },
                        "required": ["order_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_current_talk_time",
                    "description": "Get current talk time in minutes to monitor conversation duration",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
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
            "get_delivery_zones": get_delivery_zones,
            "validate_delivery_address": validate_delivery_address,
            "update_customer_contact_info": update_customer_contact_info,
            "update_order_delivery_info": update_order_delivery_info,
            "finalize_order": finalize_order,
            "get_current_talk_time": get_current_talk_time
        }
    
    def start_conversation(self):
        """Start tracking conversation time."""
        self.conversation_start_time = datetime.now()
    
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
        return self.get_talk_time_minutes() >= (self.talk_time_threshold * 0.8)
    
    def is_over_time_limit(self) -> bool:
        """Check if conversation has exceeded the time limit."""
        return self.get_talk_time_minutes() >= self.talk_time_threshold
    
    def get_time_remaining_minutes(self) -> float:
        """Get remaining time in minutes before hitting the threshold."""
        return max(0, self.talk_time_threshold - self.get_talk_time_minutes())
    
    def get_talk_time_status(self) -> Dict[str, Any]:
        """Get comprehensive talk time status."""
        return {
            "talk_time_seconds": self.get_talk_time_seconds(),
            "talk_time_minutes": round(self.get_talk_time_minutes(), 2),
            "threshold_minutes": self.talk_time_threshold,
            "time_remaining_minutes": round(self.get_time_remaining_minutes(), 2),
            "is_approaching_limit": self.is_approaching_time_limit(),
            "is_over_limit": self.is_over_time_limit(),
            "conversation_started": self.conversation_start_time is not None
        }
    
    def process_message(self, user_message: str, conversation_history: List[Dict] = None) -> str:
        """Process a user message and return the agent's response."""
        
        # Start conversation timing if not already started
        if self.conversation_start_time is None:
            self.start_conversation()
        
        # Prepare conversation history
        if conversation_history is None:
            conversation_history = []
        
        # Get current talk time status
        talk_time_status = self.get_talk_time_status()
        
        # Create dynamic system message with talk time awareness
        base_instructions = self.agent_config["instructions"]
        
        # Add talk time context to system message
        time_context = f"""
        
TALK TIME AWARENESS:
- Current talk time: {talk_time_status['talk_time_minutes']:.1f} minutes
- Time remaining: {talk_time_status['time_remaining_minutes']:.1f} minutes  
- Threshold: {talk_time_status['threshold_minutes']} minutes
"""
        
        if talk_time_status['is_over_limit']:
            time_context += """
- ⚠️ TIME LIMIT EXCEEDED! You MUST wrap up the conversation immediately.
- Prioritize completing the current order quickly or suggest the customer call back.
- Be polite but efficient - no unnecessary questions or lengthy explanations.
"""
        elif talk_time_status['is_approaching_limit']:
            time_context += """
- ⚠️ APPROACHING TIME LIMIT! Speed up the conversation.
- Focus on essential order details only - skip optional items or lengthy descriptions.
- Efficiently guide customer toward order completion.
"""
        else:
            time_context += """
- Time is available for normal conversation flow.
- Follow standard order-taking procedures.
"""
        
        system_message_with_time = base_instructions + time_context
        
        messages = [
            {"role": "system", "content": system_message_with_time},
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
                    "tool_calls": [tc.model_dump() for tc in message.tool_calls]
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
    """Main function to run the order agent in interactive mode."""
    print("🤖 Restaurant Order Agent - Ready to take orders!")
    print("=" * 50)
    print("Welcome to our restaurant! How may I help you today?")
    print("(Type 'quit' to exit)")
    print()
    
    try:
        agent = RestaurantOrderAgent()
        conversation_history = []
        
        while True:
            try:
                # Get user input
                user_input = input("Customer: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\nAgent: Thank you for calling! Have a great day!")
                    break
                
                if not user_input:
                    continue
                
                # Process the message
                response = agent.process_message(user_input, conversation_history)
                print(f"Agent: {response}")
                
                # Show talk time status (for debugging - can be removed in production)
                talk_time_status = agent.get_talk_time_status()
                if talk_time_status['is_approaching_limit'] or talk_time_status['is_over_limit']:
                    print(f"[Talk Time: {talk_time_status['talk_time_minutes']:.1f}min / {talk_time_status['threshold_minutes']}min]")
                print()
                
                # Update conversation history
                conversation_history.append({"role": "user", "content": user_input})
                conversation_history.append({"role": "assistant", "content": response})
                
                # Keep conversation history manageable (last 20 messages)
                if len(conversation_history) > 20:
                    conversation_history = conversation_history[-20:]
                    
            except KeyboardInterrupt:
                print("\n\nAgent: Thank you for calling! Have a great day!")
                break
            except Exception as e:
                print(f"Error: {e}")
                
    except Exception as e:
        print(f"Failed to start order agent: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())