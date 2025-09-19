"""
LLM wrapper to fix compatibility issues with browser-use and Pydantic models
"""

import logging
from typing import Any, Dict, List
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage

logger = logging.getLogger(__name__)


class BrowserUseLLMWrapper:
    """
    Wrapper class for LLM models to fix compatibility with browser-use.
    
    This wrapper addresses the issue where browser-use tries to dynamically add
    attributes to Pydantic-based LLM models, which is not allowed in Pydantic v2.
    """
    
    def __init__(self, llm: BaseChatModel):
        self._llm = llm
        # Copy all attributes from the original LLM
        for attr_name in dir(llm):
            if not attr_name.startswith('_') and attr_name != 'ainvoke':
                try:
                    setattr(self, attr_name, getattr(llm, attr_name))
                except AttributeError:
                    pass
    
    async def ainvoke(self, *args, **kwargs) -> Any:
        """Async invoke method that delegates to the wrapped LLM"""
        return await self._llm.ainvoke(*args, **kwargs)
    
    def invoke(self, *args, **kwargs) -> Any:
        """Sync invoke method that delegates to the wrapped LLM"""
        return self._llm.invoke(*args, **kwargs)
    
    def with_structured_output(self, schema, **kwargs):
        """Delegate structured output to the wrapped LLM"""
        return self._llm.with_structured_output(schema, **kwargs)
    
    def __getattr__(self, name: str) -> Any:
        """Fallback to the wrapped LLM for any missing attributes"""
        # Handle special attributes that browser-use expects but LLMs don't have
        if name == 'provider':
            # Derive provider from the class name
            class_name = self._llm.__class__.__name__.lower()
            if 'groq' in class_name:
                return 'groq'
            elif 'google' in class_name or 'gemini' in class_name:
                return 'google'
            elif 'openai' in class_name:
                return 'openai'
            elif 'anthropic' in class_name or 'claude' in class_name:
                return 'anthropic'
            elif 'ollama' in class_name:
                return 'ollama'
            else:
                return 'unknown'
        
        try:
            return getattr(self._llm, name)
        except AttributeError:
            # Return a sensible default for missing attributes
            if name == 'model':
                return getattr(self._llm, 'model_name', 'unknown')
            elif name == 'get':
                # Add dict-like get method for LangChain compatibility
                return lambda key, default=None: getattr(self._llm, key, default) if hasattr(self._llm, key) else default
            # For any other missing attribute, raise AttributeError instead of returning None
            # This prevents 'NoneType' object is not callable errors
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'") from None
    
    def __setattr__(self, name: str, value: Any) -> None:
        """Allow setting any attribute without Pydantic restrictions"""
        object.__setattr__(self, name, value)
    
    @property
    def model_name(self) -> str:
        """Get the model name from the wrapped LLM"""
        if hasattr(self._llm, 'model_name'):
            return self._llm.model_name
        elif hasattr(self._llm, 'model'):
            return self._llm.model
        else:
            return 'Unknown'
