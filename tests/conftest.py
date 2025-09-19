"""Test configuration for pytest."""

import pytest
import os
import sys
from unittest.mock import patch

# Add src to Python path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


@pytest.fixture(scope="session")
def test_env():
    """Set up test environment variables."""
    test_vars = {
        'GROQ_API_KEY': 'test_groq_key',
        'DEFAULT_LLM_PROVIDER': 'groq',
        'BROWSER_HEADLESS': 'true',
        'SAVE_SCREENSHOTS': 'false',
        'LOG_LEVEL': 'WARNING'  # Reduce log noise during tests
    }
    
    with patch.dict(os.environ, test_vars):
        yield


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    from unittest.mock import Mock
    
    mock = Mock()
    mock.model_name = "test-model"
    return mock


@pytest.fixture
def sample_prompts():
    """Sample prompts for testing."""
    return [
        "Search Google for Python tutorials",
        "Go to example.com and get the page title",
        "Extract all links from this page",
        "Fill a contact form with test data"
    ]
