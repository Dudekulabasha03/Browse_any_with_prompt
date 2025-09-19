"""Integration tests for end-to-end functionality."""

import pytest
import asyncio
import os
from unittest.mock import patch

from src.core.browser_engine import BrowserEngine


@pytest.mark.integration
@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="GROQ_API_KEY not set")
class TestEndToEndIntegration:
    """End-to-end integration tests."""
    
    async def test_basic_search_task(self):
        """Test a basic search task end-to-end."""
        engine = BrowserEngine("groq", "llama3-8b-8192")
        
        try:
            # Initialize
            result = await engine.initialize()
            assert result["status"] == "success"
            
            # Execute a simple search task
            prompt = "Go to google.com and search for 'python programming'"
            result = await engine.execute_prompt(prompt)
            
            # Check execution completed
            assert result["status"] == "success"
            assert result["prompt"] == prompt
            assert "timestamp" in result
            assert len(engine.session_history) == 1
            
        finally:
            await engine.close()
    
    async def test_session_management(self):
        """Test session history management."""
        engine = BrowserEngine("groq", "llama3-8b-8192")
        
        try:
            # Initialize
            await engine.initialize()
            
            # Execute multiple tasks
            task1 = "Go to example.com"
            task2 = "Get the page title"
            
            await engine.execute_prompt(task1)
            await engine.execute_prompt(task2)
            
            # Check session history
            assert len(engine.session_history) == 2
            
            # Get session info
            info = await engine.get_session_info()
            assert info["history_count"] == 2
            assert info["status"] == "initialized"
            
            # Clear session
            await engine.clear_session()
            assert len(engine.session_history) == 0
            
        finally:
            await engine.close()


@pytest.mark.integration 
class TestMockIntegration:
    """Integration tests with mocked dependencies."""
    
    @patch('src.core.browser_engine.Agent')
    @patch('src.core.browser_engine.LLMFactory.create_llm')
    async def test_full_workflow_mock(self, mock_create_llm, mock_agent_class):
        """Test full workflow with mocked dependencies."""
        # Setup mocks
        mock_llm = mock_create_llm.return_value
        mock_agent = mock_agent_class.return_value
        mock_agent.run = asyncio.coroutine(lambda: type('Result', (), {
            'history': [type('History', (), {'state': type('State', (), {'url': 'https://google.com'})()})()],
            'is_done': lambda: True
        })())
        mock_agent.close = asyncio.coroutine(lambda: None)()
        
        engine = BrowserEngine("groq", "llama3-8b-8192")
        
        try:
            # Test initialization
            init_result = await engine.initialize()
            assert init_result["status"] == "success"
            
            # Test prompt execution
            result = await engine.execute_prompt("Test search")
            assert result["status"] == "success"
            
            # Test session info
            info = await engine.get_session_info()
            assert info["provider"] == "groq"
            assert info["history_count"] == 1
            
        finally:
            await engine.close()
