"""LLM Provider Factory for Browse Any With Prompt."""

import os
import logging
import requests
from typing import Optional, Any
from dotenv import load_dotenv

from .config import DEFAULT_PROVIDER, DEFAULT_MODEL_MAPPING
from .llm_patcher import patch_llm_for_browser_use

load_dotenv()
logger = logging.getLogger(__name__)


def get_llm_model(provider: str, **kwargs):
    """
    Get LLM model with enhanced multi-provider support.
    Based on the browser-use web-ui implementation.
    """
    # Set defaults from config
    if not kwargs.get("model_name") and provider in DEFAULT_MODEL_MAPPING:
        kwargs["model_name"] = DEFAULT_MODEL_MAPPING[provider]
    
    # Handle Ollama (no API key required)
    if provider == "ollama":
        if not kwargs.get("base_url", ""):
            base_url = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434")
        else:
            base_url = kwargs.get("base_url")
            
        # Test Ollama connection
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise ConnectionError("Ollama server not responding")
        except Exception as e:
            logger.warning(f"Could not connect to Ollama at {base_url}: {e}")
            logger.info("Make sure Ollama is running: `ollama serve`")
            raise
    else:
        # Handle API key for other providers
        env_var = f"{provider.upper()}_API_KEY"
        api_key = kwargs.get("api_key", "") or os.getenv(env_var, "")
        if not api_key:
            error_msg = f"💥 {provider.upper()} API key not found! 🔑 Please set the `{env_var}` environment variable."
            raise ValueError(error_msg)
        kwargs["api_key"] = api_key
    
    # Create specific LLM instances
    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=kwargs.get("model_name", "llama3-8b-8192"),
            temperature=kwargs.get("temperature", 0.1),
            groq_api_key=kwargs["api_key"],
        )
    
    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        base_url = kwargs.get("base_url", "https://api.anthropic.com")
        return ChatAnthropic(
            model=kwargs.get("model_name", "claude-3-5-sonnet-20241022"),
            temperature=kwargs.get("temperature", 0.1),
            base_url=base_url,
            api_key=kwargs["api_key"],
        )
    
    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        base_url = kwargs.get("base_url", os.getenv("OPENAI_ENDPOINT", "https://api.openai.com/v1"))
        return ChatOpenAI(
            model=kwargs.get("model_name", "gpt-4o-mini"),
            temperature=kwargs.get("temperature", 0.1),
            base_url=base_url,
            api_key=kwargs["api_key"],
        )
    
    elif provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=kwargs.get("model_name", "gemini-2.0-flash"),
            temperature=kwargs.get("temperature", 0.1),
            api_key=kwargs["api_key"],
        )
    
    elif provider == "ollama":
        from langchain_ollama import ChatOllama
        base_url = kwargs.get("base_url", os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434"))
        return ChatOllama(
            model=kwargs.get("model_name", "qwen2.5:7b"),
            temperature=kwargs.get("temperature", 0.1),
            num_ctx=kwargs.get("num_ctx", 32000),
            num_predict=kwargs.get("num_predict", 1024),
            base_url=base_url,
        )
    
    else:
        raise ValueError(f"Unsupported provider: {provider}")


class LLMFactory:
    """Factory class for creating LLM instances based on provider."""
    
    @staticmethod
    def create_llm(provider: str = None, model: str = None, **kwargs) -> Any:
        """Create an LLM instance based on the provider."""
        provider = provider or os.getenv("DEFAULT_LLM_PROVIDER", DEFAULT_PROVIDER)
        model = model or DEFAULT_MODEL_MAPPING.get(provider)
        
        logger.info(f"Creating LLM instance: {provider} with model {model}")
        
        # Use the get_llm_model function which is compatible with browser-use
        raw_llm = get_llm_model(provider, model_name=model, **kwargs)
        
        # Patch the LLM to allow dynamic attribute assignment
        return patch_llm_for_browser_use(raw_llm)
