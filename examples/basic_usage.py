#!/usr/bin/env python3
"""Basic usage examples for Browse Any With Prompt."""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.browser_engine import BrowserEngine
from src.core.prompt_templates import PromptBuilder

load_dotenv()


async def basic_search_example():
    """Example: Basic web search."""
    print("🔍 Example 1: Basic Web Search")
    
    engine = BrowserEngine("groq", "llama3-8b-8192")
    
    try:
        # Initialize
        init_result = await engine.initialize()
        if init_result["status"] == "error":
            print(f"❌ Initialization failed: {init_result['message']}")
            return
        
        print("✅ Engine initialized")
        
        # Execute search prompt
        prompt = "Go to google.com and search for 'AI browser automation'"
        result = await engine.execute_prompt(prompt)
        
        if result["status"] == "success":
            print(f"✅ Search completed: {result['result']['summary']}")
        else:
            print(f"❌ Search failed: {result['message']}")
    
    finally:
        await engine.close()


async def template_based_example():
    """Example: Using prompt templates."""
    print("\n📋 Example 2: Template-Based Automation")
    
    engine = BrowserEngine("groq", "llama3-8b-8192")
    
    try:
        # Initialize
        await engine.initialize()
        
        # Build prompt from template
        prompt = PromptBuilder.build_prompt(
            "search_and_extract",
            query="Python web frameworks",
            search_engine="google.com",
            num_results=3,
            output_format="json"
        )
        
        print(f"📝 Generated prompt: {prompt[:100]}...")
        
        # Execute template-based prompt
        result = await engine.execute_prompt(prompt)
        
        if result["status"] == "success":
            print(f"✅ Template execution completed")
        else:
            print(f"❌ Template execution failed: {result['message']}")
    
    finally:
        await engine.close()


async def data_extraction_example():
    """Example: Data extraction from a website."""
    print("\n📊 Example 3: Data Extraction")
    
    engine = BrowserEngine("groq", "llama3-8b-8192")
    
    try:
        # Initialize
        await engine.initialize()
        
        # Data extraction prompt
        prompt = """
        Go to news.ycombinator.com and extract the top 5 stories.
        For each story, get:
        - Title
        - Points/Score
        - Number of comments
        - URL
        
        Return as JSON format.
        """
        
        result = await engine.execute_prompt(prompt.strip())
        
        if result["status"] == "success":
            print(f"✅ Data extraction completed")
            print(f"📋 Details: {result['result']['summary']}")
        else:
            print(f"❌ Data extraction failed: {result['message']}")
    
    finally:
        await engine.close()


async def session_management_example():
    """Example: Session management and history."""
    print("\n📈 Example 4: Session Management")
    
    engine = BrowserEngine("groq", "llama3-8b-8192")
    
    try:
        # Initialize
        await engine.initialize()
        
        # Execute multiple tasks
        tasks = [
            "Go to example.com",
            "Get the page title and main heading",
            "Check if there are any links on the page"
        ]
        
        for i, task in enumerate(tasks, 1):
            print(f"🚀 Task {i}: {task}")
            result = await engine.execute_prompt(task)
            
            if result["status"] == "success":
                print(f"✅ Task {i} completed")
            else:
                print(f"❌ Task {i} failed: {result['message']}")
        
        # Check session info
        info = await engine.get_session_info()
        print(f"📊 Session completed with {info['history_count']} tasks")
        
        # Clear session
        await engine.clear_session()
        print("🧹 Session cleared")
    
    finally:
        await engine.close()


def main():
    """Run all examples."""
    print("🚀 Browse Any With Prompt - Usage Examples")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY environment variable is required")
        print("Please set your Groq API key in the .env file")
        return
    
    # Run examples
    asyncio.run(basic_search_example())
    asyncio.run(template_based_example())
    asyncio.run(data_extraction_example())
    asyncio.run(session_management_example())
    
    print("\n🎉 All examples completed!")
    print("💡 Try running the web UI: python main.py --mode webui")


if __name__ == "__main__":
    main()
