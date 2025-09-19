# 🚀 Browse Any With Prompt


## ✨ Features

- 🤖 **Natural Language Control** - Control browsers with simple English commands
- ⚡ **Groq,Ollama,Google Integration** - Ultra-fast AI inference with Groq,Google API,Local Ollama model
- 🌐 **Web UI Interface** - User-friendly Gradio interface 
- 📊 **Data Extraction** - Extract structured data from any website
- 🔄 **Form Automation** - Automatically fill and submit web forms
- 📱 **Multi-Provider Support** - Works with OpenAI, Anthropic, Google, Ollama and more
- 🧪 **Test Suite** - Comprehensive testing to ensure reliability

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd browse_any_with_prompt

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install playwright browsers
playwright install chromium --with-deps
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your Groq API key:
# GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run the Application

```bash
# Start web UI
python main.py --mode webui

# Or run CLI mode
python main.py --mode cli

# Or run tests
pytest tests/
```

## 📖 Usage Examples

### Natural Language Commands

```python
# Search and extract data
"Search Google for Python tutorials and extract the top 5 results"

# Form automation  
"Fill the contact form with name 'John Doe' and email 'john@example.com'"

# Data extraction
"Extract all product prices from this e-commerce page"

# Navigation
"Navigate to reddit.com and find the top posts in r/programming"
```

### Programmatic Usage

```python
from src.core.browser_engine import BrowserEngine

engine = BrowserEngine()
await engine.initialize()

result = await engine.execute_prompt(
    "Search for AI news and summarize the top 3 articles"
)
print(result)
```

## 🧪 Testing

Run the test suite to verify everything works:

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/unit/        # Unit tests
pytest tests/integration/ # Integration tests

# Run with verbose output
pytest -v
```

## 🔧 Configuration

See `.env.example` for all available configuration options.

## 📁 Project Structure

```
browse_any_with_prompt/
├── src/
│   ├── core/           # Core browser automation logic
│   ├── ui/             # Web interface components  
│   ├── utils/          # Utility functions
│   └── agents/         # AI agent implementations
├── tests/              # Test suite
├── examples/           # Example scripts
├── config/             # Configuration files
└── docs/              # Documentation
```


