#!/usr/bin/env python3
"""Demo script to test web UI functionality."""

import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ui.web_interface import WebInterface


def main():
    """Run web UI demo."""
    print("🌐 Starting Browse Any With Prompt Web UI Demo")
    print("This will start the web interface on http://127.0.0.1:7788")
    print("You can test the UI without API keys to verify the interface works.")
    print("=" * 50)
    
    try:
        interface = WebInterface()
        interface.launch(host="127.0.0.1", port=7788, share=False)
    except KeyboardInterrupt:
        print("\\n👋 Demo stopped by user")
    except Exception as e:
        print(f"❌ Error starting demo: {e}")


if __name__ == "__main__":
    main()
