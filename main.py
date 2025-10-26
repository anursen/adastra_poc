#!/usr/bin/env python3
"""
Main entry point for the Adastra POC application.
Starts both the Menu API server and the Order Agent in parallel.
"""

import signal
import sys
import subprocess
import threading
import time
from pathlib import Path

def run_menu_api():
    """Run the Menu API server."""
    print("🚀 Starting Menu API server...")
    try:
        # Change to restaurant_api directory and run the API
        api_dir = Path(__file__).parent / "restaurant_api"
        subprocess.run([
            sys.executable, "menu_api.py"
        ], cwd=api_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Menu API server failed: {e}")
    except KeyboardInterrupt:
        print("🛑 Menu API server interrupted")

def run_order_agent():
    """Run the Order Agent."""
    print("🤖 Starting Order Agent...")
    try:
        # Change to agent directory and run the agent
        agent_dir = Path(__file__).parent / "agent"
        subprocess.run([
            sys.executable, "order_agent.py"
        ], cwd=agent_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Order Agent failed: {e}")
    except KeyboardInterrupt:
        print("🛑 Order Agent interrupted")

def wait_for_menu_api(max_retries=30, delay=1):
    """Wait for the Menu API to be ready."""
    # Try to import requests, if not available, skip health check
    try:
        import requests
    except ImportError:
        print("⚠️  'requests' not available, skipping health check")
        print("   Installing requests: pip install requests")
        time.sleep(3)  # Give the API some time to start
        return True
    
    for i in range(max_retries):
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                print("✅ Menu API is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        
        if i == 0:
            print("⏳ Waiting for Menu API to be ready...")
        time.sleep(delay)
    
    print("❌ Menu API failed to start within expected time")
    return False

def signal_handler(signum, _):
    """Handle shutdown signals gracefully."""
    print(f"\n🛑 Received signal {signum}. Shutting down gracefully...")
    sys.exit(0)

def main():
    """Main function to orchestrate the application startup."""
    print("=" * 60)
    print("🍕 ADASTRA POC - Restaurant Order System")
    print("=" * 60)
    print()
    
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start Menu API in a separate thread
        api_thread = threading.Thread(target=run_menu_api, daemon=True)
        api_thread.start()
        
        # Wait for Menu API to be ready
        if not wait_for_menu_api():
            print("❌ Failed to start Menu API. Exiting...")
            return 1
        
        print()
        print("=" * 60)
        print("🎉 Menu API is running at: http://localhost:8000")
        print("📖 API Documentation: http://localhost:8000/docs")
        print("=" * 60)
        print()
        
        # Start Order Agent (this will block and provide the CLI interface)
        print("Starting Order Agent CLI...")
        print("Note: The Order Agent will run in interactive mode.")
        print("Type 'quit' in the agent to exit the entire system.")
        print()
        
        run_order_agent()
        
    except KeyboardInterrupt:
        print("\n🛑 Application interrupted by user")
        return 0
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"❌ Process error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)