#!/usr/bin/env python3
"""
Simple demo script for the Restaurant Order Agent
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'agent'))

def demo_with_openai():

    print("🤖 Starting Restaurant Order Agent with OpenAI...")
    print("Type 'quit' to exit")
    print("-" * 50)
    
    try:
        from agent.order_agent import RestaurantOrderAgent
        
        # Agent will use system environment OPENAI_API_KEY automatically
        agent = RestaurantOrderAgent(
            config_path="agent/agent_config.yaml"
        )
        
        conversation_history = []
        
        while True:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
                
            response = agent.process_message(user_input, conversation_history)
            print(f"Agent: {response}")
            
            # Update conversation history
            conversation_history.append({"role": "user", "content": user_input})
            conversation_history.append({"role": "assistant", "content": response})
            
    except Exception as e:
        print(f"Error: {e}")
        print("Falling back to tools-only demo...")
        demo_without_openai()

if __name__ == "__main__":

    print("Select demo mode:")
    print("Full agent with OpenAI")
    
    demo_with_openai()
