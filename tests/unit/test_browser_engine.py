"""Unit tests for browser engine functionality."""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
import os

from src.core.browser_engine import BrowserEngine
from src.utils.config import DEFAULT_PROVIDER


@pytest.fixture
def mock_env():
    """Mock environment variables for testing."""
    with patch.dict(os.environ, {
        'GROQ_API_KEY': 'test_groq_key',
        'DEFAULT_LLM_PROVIDER': 'groq',
        'BROWSER_HEADLESS': 'true',
        'SAVE_SCREENSHOTS': 'false'
    }):
        yield


@pytest.fixture
def browser_engine():
    """Create a browser engine instance for testing."""
    return BrowserEngine(provider="groq", model="llama3-8b-8192")


class TestBrowserEngine:
    """Test cases for BrowserEngine class."""
    
    def test_initialization(self, browser_engine):
        """Test browser engine initialization."""
        assert browser_engine.provider == "groq"
        assert browser_engine.model == "llama3-8b-8192"
        assert browser_engine.llm is None
        assert browser_engine.agent is None
        assert browser_engine.session_history == []
    
    @patch('src.core.browser_engine.LLMFactory.create_llm')
    async def test_initialize_success(self, mock_create_llm, browser_engine, mock_env):
        """Test successful engine initialization."""
        # Mock LLM creation
        mock_llm = Mock()
        mock_create_llm.return_value = mock_llm
        
        result = await browser_engine.initialize()
        
        assert result["status"] == "success"
        assert "initialized with groq" in result["message"]
        assert browser_engine.llm == mock_llm
        mock_create_llm.assert_called_once()
    
    @patch('src.core.browser_engine.LLMFactory.create_llm')
    async def test_initialize_failure(self, mock_create_llm, browser_engine, mock_env):
        """Test engine initialization failure."""
        # Mock LLM creation failure
        mock_create_llm.side_effect = Exception("API key missing")
        
        result = await browser_engine.initialize()
        
        assert result["status"] == "error"
        assert "API key missing" in result["message"]
        assert browser_engine.llm is None
    
    @patch('src.core.browser_engine.Agent')
    @patch('src.core.browser_engine.LLMFactory.create_llm')
    async def test_execute_prompt_success(self, mock_create_llm, mock_agent_class, browser_engine, mock_env):
        """Test successful prompt execution."""
        # Setup mocks
        mock_llm = Mock()
        mock_create_llm.return_value = mock_llm
        
        mock_agent = AsyncMock()
        mock_agent.run.return_value = Mock(
            history=[Mock(state=Mock(url="https://example.com"))],
            is_done=lambda: True
        )
        mock_agent.close = AsyncMock()
        mock_agent_class.return_value = mock_agent
        
        # Execute prompt
        result = await browser_engine.execute_prompt("Search Google for Python")
        
        assert result["status"] == "success"
        assert result["prompt"] == "Search Google for Python"
        assert "timestamp" in result
        assert len(browser_engine.session_history) == 1
        
        # Verify agent was created and called
        mock_agent_class.assert_called_once()
        mock_agent.run.assert_called_once()
        mock_agent.close.assert_called_once()
    
    async def test_execute_prompt_without_initialization(self, browser_engine):
        """Test prompt execution without prior initialization."""
        with patch('src.core.browser_engine.LLMFactory.create_llm') as mock_create_llm:
            mock_create_llm.side_effect = Exception("No API key")
            
            result = await browser_engine.execute_prompt("test prompt")
            
            assert result["status"] == "error"
            assert "No API key" in result["message"]
    
    async def test_get_session_info(self, browser_engine):
        """Test getting session information."""
        info = await browser_engine.get_session_info()
        
        assert info["provider"] == "groq"
        assert info["model"] == "llama3-8b-8192"
        assert info["history_count"] == 0
        assert info["status"] == "not_initialized"
    
    async def test_clear_session(self, browser_engine):
        """Test clearing session history."""
        # Add some history
        browser_engine.session_history = [{"test": "data"}]
        
        await browser_engine.clear_session()
        
        assert browser_engine.session_history == []
    
    async def test_close(self, browser_engine):
        """Test engine cleanup."""
        # Setup mock agent
        mock_agent = AsyncMock()
        browser_engine.agent = mock_agent
        browser_engine.llm = Mock()
        
        await browser_engine.close()
        
        assert browser_engine.agent is None
        assert browser_engine.llm is None
        mock_agent.close.assert_called_once()


@pytest.mark.integration
class TestBrowserEngineIntegration:
    """Integration tests that require actual dependencies."""
    
    @pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="GROQ_API_KEY not set")
    async def test_real_initialization(self):
        """Test initialization with real Groq API."""
        engine = BrowserEngine("groq", "llama3-8b-8192")
        
        result = await engine.initialize()
        
        try:
            assert result["status"] == "success"
            assert engine.llm is not None
        finally:
            await engine.close()
