#!/usr/bin/env python3
"""Main entry point for Browse Any With Prompt."""

import argparse
import asyncio
import logging
import os
from dotenv import load_dotenv

from src.core.browser_engine import BrowserEngine
from src.ui.web_interface import WebInterface
from src.utils.config import DEFAULT_PROVIDER, APP_CONFIG

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=getattr(logging, APP_CONFIG["log_level"]),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def run_cli_mode(provider: str = DEFAULT_PROVIDER, model: str = None):
    """Run interactive CLI mode for browser automation."""
    print(f"""
🚀 Browse Any With Prompt - CLI Mode
Provider: {provider}
Model: {model or 'default'}

Enter natural language commands to control the browser.
Examples:
- "Search Google for Python tutorials"  
- "Go to reddit.com and find top posts in r/programming"
- "Extract product prices from this e-commerce page"

Type 'quit' or 'exit' to stop.
Type 'help' for more commands.
""")
    
    engine = BrowserEngine(provider, model)
    
    try:
        # Initialize the engine
        init_result = await engine.initialize()
        if init_result["status"] == "error":
            print(f"❌ Failed to initialize: {init_result['message']}")
            return
        
        print(f"✅ {init_result['message']}")
        print("🤖 Ready for browser automation!")
        
        while True:
            try:
                # Get user input
                user_input = input("\n🔥 Enter your browser task: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() in ['help', 'h']:
                    show_help()
                    continue
                elif user_input.lower() in ['status', 's']:
                    status = await engine.get_session_info()
                    print(f"📊 Session Status: {status}")
                    continue
                elif user_input.lower() in ['clear', 'c']:
                    await engine.clear_session()
                    continue
                elif not user_input:
                    continue
                
                print("🚀 Processing your request...")
                
                # Execute the prompt
                result = await engine.execute_prompt(user_input)
                
                if result["status"] == "success":
                    print(f"✅ Task completed!")
                    print(f"📋 Result: {result['result']['summary']}")
                else:
                    print(f"❌ Task failed: {result['message']}")
                    
            except KeyboardInterrupt:
                print("\n🛑 Interrupted by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    finally:
        # Cleanup
        print("🧹 Cleaning up...")
        await engine.close()
        print("👋 Goodbye!")


def show_help():
    """Show help information."""
    print("""
🆘 Available Commands:

Interactive Commands:
  help, h          - Show this help message
  status, s        - Show session status and statistics
  clear, c         - Clear session history
  quit, exit, q    - Exit the application

Natural Language Examples:
  📍 Navigation:     "Go to google.com and search for AI news"
  📝 Forms:          "Fill the login form with username admin and password secret"
  📊 Data:           "Extract all product names and prices from this page"
  🔍 Search:         "Search for the latest Python tutorials and summarize top 3"
  👀 Monitoring:     "Watch this page for price changes"

Tips:
  - Be specific about what you want to accomplish
  - Mention the website/URL if you want to navigate somewhere specific
  - Specify output format (JSON, CSV, etc.) for data extraction
  - Use clear, descriptive language for best results
""")


def run_web_ui(host: str = None, port: int = None):
    """Run the web UI interface."""
    print("🌐 Starting Browse Any With Prompt Web UI...")
    
    interface = WebInterface()
    interface.launch(host, port)


def main():
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(description="Browse Any With Prompt")
    parser.add_argument(
        "--mode", 
        choices=["cli", "webui"],
        default="webui",
        help="Run mode: cli (interactive terminal) or webui (web interface)"
    )
    parser.add_argument(
        "--provider",
        default=os.getenv("DEFAULT_LLM_PROVIDER", DEFAULT_PROVIDER),
        help="LLM provider to use"
    )
    parser.add_argument(
        "--model",
        help="Specific model name to use"
    )
    parser.add_argument(
        "--host",
        default=APP_CONFIG["host"],
        help="Host for web UI mode"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=APP_CONFIG["port"],
        help="Port for web UI mode"
    )
    
    args = parser.parse_args()
    
    if args.mode == "cli":
        print("🎮 Starting CLI Mode")
        asyncio.run(run_cli_mode(args.provider, args.model))
    elif args.mode == "webui":
        print("🌐 Starting Web UI Mode")
        run_web_ui(args.host, args.port)


if __name__ == "__main__":
    main()
