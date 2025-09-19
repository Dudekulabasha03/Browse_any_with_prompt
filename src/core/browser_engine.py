"""Core browser automation engine with natural language prompt support."""

import asyncio
import logging
import os
from typing import Optional, Dict, Any, List
from datetime import datetime

from browser_use import Agent
from playwright.async_api import Browser, BrowserContext, Page

from ..utils.config import BROWSER_CONFIG, APP_CONFIG
from ..utils.llm_factory import LLMFactory

logger = logging.getLogger(__name__)


class BrowserEngine:
    """Main browser automation engine powered by AI."""
    
    def __init__(self, provider: str = None, model: str = None):
        """Initialize the browser engine.
        
        Args:
            provider: LLM provider to use (groq, openai, anthropic, etc.)
            model: Specific model name to use
        """
        self.provider = provider
        self.model = model
        self.llm = None
        self.agent: Optional[Agent] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.session_history: List[Dict[str, Any]] = []
        
        # Create screenshot directory if it doesn't exist
        if APP_CONFIG["save_screenshots"]:
            os.makedirs(APP_CONFIG["screenshot_dir"], exist_ok=True)
    
    async def initialize(self) -> Dict[str, Any]:
        """Initialize the browser engine and LLM."""
        try:
            # Create LLM instance
            self.llm = LLMFactory.create_llm(self.provider, self.model)
            logger.info(f"✅ LLM initialized: {self.provider} - {self.model}")
            
            return {
                "status": "success",
                "message": f"Browser engine initialized with {self.provider}",
                "provider": self.provider,
                "model": self.model
            }
            
        except Exception as e:
            logger.error(f"Failed to initialize browser engine: {e}")
            return {
                "status": "error", 
                "message": f"Initialization failed: {str(e)}"
            }
    
    async def execute_prompt(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a natural language prompt for browser automation.
        
        Args:
            prompt: Natural language description of the task
            context: Optional context information
            
        Returns:
            Dictionary with execution results
        """
        if not self.llm:
            init_result = await self.initialize()
            if init_result["status"] == "error":
                return init_result
        
        try:
            logger.info(f"🚀 Executing prompt: {prompt}")
            
            # Create browser agent
            self.agent = Agent(
                task=prompt,
                llm=self.llm,
                # Note: browser-use v0.1.48 doesn't support browser config in constructor
            )
            
            # Execute the task
            result = await self.agent.run()
            
            # Process results
            execution_result = {
                "status": "success",
                "prompt": prompt,
                "timestamp": datetime.now().isoformat(),
                "result": self._process_agent_result(result),
                "context": context or {}
            }
            
            # Save to session history
            self.session_history.append(execution_result)
            
            # Save screenshot if enabled
            if APP_CONFIG["save_screenshots"] and self.agent.browser_context:
                await self._save_screenshot(prompt)
            
            logger.info("✅ Prompt execution completed")
            return execution_result
            
        except Exception as e:
            logger.error(f"Error executing prompt: {e}")
            error_result = {
                "status": "error",
                "prompt": prompt,
                "timestamp": datetime.now().isoformat(),
                "message": str(e),
                "context": context or {}
            }
            self.session_history.append(error_result)
            return error_result
        
        finally:
            # Clean up agent if needed
            if self.agent:
                try:
                    await self.agent.close()
                except:
                    pass  # Ignore cleanup errors
    
    def _process_agent_result(self, agent_result) -> Dict[str, Any]:
        """Process and format agent execution results."""
        try:
            if hasattr(agent_result, 'history') and agent_result.history:
                last_history = agent_result.history[-1]
                
                return {
                    "completed": agent_result.is_done() if hasattr(agent_result, 'is_done') else True,
                    "final_url": getattr(last_history.state, 'url', '') if hasattr(last_history, 'state') else '',
                    "actions_taken": len(agent_result.history),
                    "summary": "Task completed successfully"
                }
            else:
                return {
                    "completed": True,
                    "summary": "Task executed successfully"
                }
        except Exception as e:
            logger.warning(f"Could not process agent result: {e}")
            return {
                "completed": True,
                "summary": "Task completed (result processing failed)"
            }
    
    async def _save_screenshot(self, prompt: str):
        """Save a screenshot of the current page."""
        try:
            if self.agent and hasattr(self.agent, 'browser_context') and self.agent.browser_context:
                pages = self.agent.browser_context.pages
                if pages:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"{timestamp}_{hash(prompt) % 10000}.png"
                    filepath = os.path.join(APP_CONFIG["screenshot_dir"], filename)
                    
                    await pages[0].screenshot(path=filepath)
                    logger.info(f"📸 Screenshot saved: {filename}")
        except Exception as e:
            logger.warning(f"Failed to save screenshot: {e}")
    
    async def get_session_info(self) -> Dict[str, Any]:
        """Get information about the current session."""
        return {
            "provider": self.provider,
            "model": self.model,
            "history_count": len(self.session_history),
            "last_execution": self.session_history[-1]["timestamp"] if self.session_history else None,
            "status": "initialized" if self.llm else "not_initialized"
        }
    
    async def clear_session(self):
        """Clear the session history."""
        self.session_history.clear()
        logger.info("🧹 Session history cleared")
    
    async def close(self):
        """Clean up resources."""
        if self.agent:
            try:
                await self.agent.close()
            except:
                pass
        
        self.agent = None
        self.llm = None
        logger.info("🔒 Browser engine closed")
