#!/usr/bin/env python3
"""Quick test script to verify Browse Any With Prompt setup."""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.browser_engine import BrowserEngine
from src.utils.config import DEFAULT_PROVIDER

load_dotenv()


async def test_basic_functionality():
    """Test basic functionality without requiring browser interaction."""
    print("🧪 Running Quick Test for Browse Any With Prompt")
    print("=" * 50)
    
    # Test 1: Engine creation
    print("1️⃣ Testing engine creation...")
    engine = BrowserEngine("groq", "llama3-8b-8192")
    assert engine.provider == "groq"
    assert engine.model == "llama3-8b-8192"
    print("✅ Engine created successfully")
    
    # Test 2: Configuration loading
    print("2️⃣ Testing configuration...")
    from src.utils.config import PROVIDER_DISPLAY_NAMES, MODEL_OPTIONS
    assert "groq" in PROVIDER_DISPLAY_NAMES
    assert "groq" in MODEL_OPTIONS
    assert len(MODEL_OPTIONS["groq"]) > 0
    print("✅ Configuration loaded successfully")
    
    # Test 3: Prompt templates
    print("3️⃣ Testing prompt templates...")
    from src.core.prompt_templates import PromptBuilder
    templates = PromptBuilder.get_available_templates()
    assert len(templates) > 0
    assert "search_and_extract" in templates
    print(f"✅ {len(templates)} templates available")
    
    # Test 4: Template building
    print("4️⃣ Testing template building...")
    prompt = PromptBuilder.build_prompt(
        "search_and_extract",
        query="test query",
        search_engine="google.com", 
        num_results=5,
        output_format="json"
    )
    assert "test query" in prompt
    assert "google.com" in prompt
    print("✅ Template building works")
    
    # Test 5: LLM initialization (if API key available)
    print("5️⃣ Testing LLM initialization...")
    if os.getenv("GROQ_API_KEY"):
        try:
            init_result = await engine.initialize()
            if init_result["status"] == "success":
                print("✅ LLM initialized successfully")
                
                # Test session info
                info = await engine.get_session_info()
                assert info["provider"] == "groq"
                print("✅ Session info works")
            else:
                print(f"⚠️ LLM initialization failed: {init_result['message']}")
        except Exception as e:
            print(f"⚠️ LLM test failed: {e}")
        finally:
            await engine.close()
    else:
        print("⚠️ GROQ_API_KEY not set, skipping LLM test")
    
    print("\n🎉 Quick test completed!")
    print("💡 To run full tests: pytest tests/")
    print("🌐 To start web UI: python main.py --mode webui")
    print("💻 To start CLI: python main.py --mode cli")


def main():
    """Main function."""
    asyncio.run(test_basic_functionality())


if __name__ == "__main__":
    main()
