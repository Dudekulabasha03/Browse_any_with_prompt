"""Utility functions for checking LLM provider availability."""

import os
import requests
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ProviderChecker:
    """Check availability and status of different LLM providers."""
    
    @staticmethod
    def check_groq_availability() -> Dict[str, Any]:
        """Check if Groq is available and configured."""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return {"available": False, "message": "GROQ_API_KEY not set"}
        
        try:
            # Try to test the API key with a simple request
            from langchain_groq import ChatGroq
            llm = ChatGroq(groq_api_key=api_key, model_name="llama3-8b-8192")
            return {"available": True, "message": "Groq API ready"}
        except Exception as e:
            return {"available": False, "message": f"Groq setup error: {str(e)}"}
    
    @staticmethod
    def check_google_availability() -> Dict[str, Any]:
        """Check if Google is available and configured."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            return {"available": False, "message": "GOOGLE_API_KEY not set"}
        
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(google_api_key=api_key, model="gemini-2.0-flash")
            return {"available": True, "message": "Google API ready"}
        except Exception as e:
            return {"available": False, "message": f"Google setup error: {str(e)}"}
    
    @staticmethod
    def check_openai_availability() -> Dict[str, Any]:
        """Check if OpenAI is available and configured."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            return {"available": False, "message": "OPENAI_API_KEY not set"}
        
        try:
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(openai_api_key=api_key, model_name="gpt-4o-mini")
            return {"available": True, "message": "OpenAI API ready"}
        except Exception as e:
            return {"available": False, "message": f"OpenAI setup error: {str(e)}"}
    
    @staticmethod
    def check_anthropic_availability() -> Dict[str, Any]:
        """Check if Anthropic is available and configured."""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key or api_key == "your_anthropic_api_key_here":
            return {"available": False, "message": "ANTHROPIC_API_KEY not set"}
        
        try:
            from langchain_anthropic import ChatAnthropic
            llm = ChatAnthropic(anthropic_api_key=api_key, model_name="claude-3-5-sonnet-20241022")
            return {"available": True, "message": "Anthropic API ready"}
        except Exception as e:
            return {"available": False, "message": f"Anthropic setup error: {str(e)}"}
    
    @staticmethod
    def check_ollama_availability() -> Dict[str, Any]:
        """Check if Ollama is available and running."""
        endpoint = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434")
        
        try:
            # Check if Ollama server is running
            response = requests.get(f"{endpoint}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                if models:
                    available_models = [model["name"] for model in models]
                    return {
                        "available": True, 
                        "message": f"Ollama running with {len(models)} models",
                        "models": available_models
                    }
                else:
                    return {
                        "available": False, 
                        "message": "Ollama running but no models installed. Run 'ollama pull qwen2.5:7b'"
                    }
            else:
                return {"available": False, "message": f"Ollama server error: {response.status_code}"}
                
        except requests.exceptions.ConnectionError:
            return {
                "available": False, 
                "message": "Ollama not running. Start with 'ollama serve'"
            }
        except Exception as e:
            return {"available": False, "message": f"Ollama check error: {str(e)}"}
    
    @staticmethod
    def check_all_providers() -> Dict[str, Dict[str, Any]]:
        """Check availability of all providers."""
        return {
            "groq": ProviderChecker.check_groq_availability(),
            "google": ProviderChecker.check_google_availability(),
            "openai": ProviderChecker.check_openai_availability(),
            "anthropic": ProviderChecker.check_anthropic_availability(),
            "ollama": ProviderChecker.check_ollama_availability(),
        }
    
    @staticmethod
    def get_available_providers() -> list:
        """Get list of currently available providers."""
        all_status = ProviderChecker.check_all_providers()
        return [provider for provider, status in all_status.items() if status["available"]]
    
    @staticmethod
    def recommend_provider() -> str:
        """Recommend the best available provider."""
        available = ProviderChecker.get_available_providers()
        
        # Priority order: groq (fast), google (good), ollama (local), openai, anthropic
        priority = ["groq", "google", "ollama", "openai", "anthropic"]
        
        for provider in priority:
            if provider in available:
                return provider
        
        return "groq"  # Default fallback
