"""
LLM patcher to fix compatibility issues with browser-use
"""

import logging
from typing import Any
from langchain_core.language_models.chat_models import BaseChatModel

logger = logging.getLogger(__name__)


def patch_llm_for_browser_use(llm: BaseChatModel) -> BaseChatModel:
    """
    Patch an LLM instance to be compatible with browser-use.
    
    This allows browser-use to dynamically add attributes without Pydantic validation errors.
    """
    
    # Store the original __setattr__ method
    original_setattr = llm.__setattr__
    
    def patched_setattr(self, name: str, value: Any) -> None:
        """Patched setattr that allows setting any attribute"""
        try:
            # Try the original setattr first
            original_setattr(name, value)
        except ValueError as e:
            if "object has no field" in str(e):
                # If it's a Pydantic field error, bypass it by setting directly on __dict__
                object.__setattr__(self, name, value)
            else:
                raise
    
    # Replace the __setattr__ method
    llm.__setattr__ = patched_setattr.__get__(llm, type(llm))
    
    # Add provider attribute if missing (browser-use expects this)
    if not hasattr(llm, 'provider'):
        class_name = llm.__class__.__name__.lower()
        if 'groq' in class_name:
            provider = 'groq'
        elif 'google' in class_name or 'gemini' in class_name:
            provider = 'google'
        elif 'openai' in class_name:
            provider = 'openai'
        elif 'anthropic' in class_name or 'claude' in class_name:
            provider = 'anthropic'
        elif 'ollama' in class_name:
            provider = 'ollama'
        else:
            provider = 'unknown'
        
        # Set the provider using object.__setattr__ to bypass Pydantic
        object.__setattr__(llm, 'provider', provider)
    
    logger.debug(f"Patched LLM {type(llm).__name__} for browser-use compatibility")
    return llm
