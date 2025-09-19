#!/usr/bin/env python3
"""Test script to verify all LLM providers work correctly."""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append('.')

from src.utils.provider_checker import ProviderChecker
from src.core.browser_engine import BrowserEngine

load_dotenv()


async def test_provider(provider_name: str):
    """Test a specific provider."""
    print(f"\n🧪 Testing {provider_name.upper()} Provider")
    print("-" * 40)
    
    try:
        # Check availability first
        if provider_name == "groq":
            status = ProviderChecker.check_groq_availability()
        elif provider_name == "google":
            status = ProviderChecker.check_google_availability()
        elif provider_name == "ollama":
            status = ProviderChecker.check_ollama_availability()
        elif provider_name == "openai":
            status = ProviderChecker.check_openai_availability()
        elif provider_name == "anthropic":
            status = ProviderChecker.check_anthropic_availability()
        else:
            print(f"❌ Unknown provider: {provider_name}")
            return False
        
        print(f"Status: {status['message']}")
        
        if not status['available']:
            print(f"⚠️ {provider_name} is not available")
            return False
        
        # Test initialization
        engine = BrowserEngine(provider_name)
        init_result = await engine.initialize()
        
        if init_result["status"] == "success":
            print(f"✅ {provider_name} initialization successful")
            
            # Get session info
            info = await engine.get_session_info()
            print(f"📊 Model: {info['model']}, Status: {info['status']}")
            
            await engine.close()
            return True
        else:
            print(f"❌ {provider_name} initialization failed: {init_result['message']}")
            return False
            
    except Exception as e:
        print(f"❌ {provider_name} test failed: {str(e)}")
        return False


async def test_simple_task(provider_name: str):
    """Test a simple browser task with the provider."""
    print(f"\n🚀 Testing simple task with {provider_name}")
    
    engine = BrowserEngine(provider_name)
    
    try:
        # Initialize
        init_result = await engine.initialize()
        if init_result["status"] == "error":
            print(f"❌ Cannot test task - initialization failed")
            return False
        
        # Execute a simple task
        prompt = "Go to example.com and get the page title"
        print(f"📝 Task: {prompt}")
        
        result = await engine.execute_prompt(prompt)
        
        if result["status"] == "success":
            print(f"✅ Task completed successfully")
            print(f"📋 Result: {result['result']['summary']}")
            return True
        else:
            print(f"❌ Task failed: {result['message']}")
            return False
    
    finally:
        await engine.close()


def main():
    """Main test function."""
    print("🧪 Browse Any With Prompt - Multi-Provider Test")
    print("=" * 60)
    
    # Check all providers first
    print("🔍 Checking all provider availability...")
    all_status = ProviderChecker.check_all_providers()
    
    available_providers = []
    for provider, status in all_status.items():
        status_icon = "✅" if status['available'] else "❌"
        print(f"{status_icon} {provider.upper()}: {status['message']}")
        if status['available']:
            available_providers.append(provider)
    
    if not available_providers:
        print("\n❌ No providers are available. Please check your configuration.")
        return
    
    print(f"\n🎯 Found {len(available_providers)} available providers: {', '.join(available_providers)}")
    
    # Test each available provider
    async def run_all_tests():
        for provider in available_providers:
            success = await test_provider(provider)
            if success:
                # Test a simple task if initialization worked
                await test_simple_task(provider)
    
    # Run the tests
    asyncio.run(run_all_tests())
    
    print("\n🎉 Multi-provider testing completed!")
    print("💡 All working providers can be used in the web UI")


if __name__ == "__main__":
    main()
