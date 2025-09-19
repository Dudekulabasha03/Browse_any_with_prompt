"""Configuration settings for Browse Any With Prompt."""

import os
from typing import Dict, List

# LLM Provider configurations
PROVIDER_DISPLAY_NAMES = {
    "groq": "Groq (Fast)",
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "google": "Google",
    "ollama": "Ollama (Local)",
}

# Default LLM provider configuration
DEFAULT_PROVIDER = "groq"
DEFAULT_MODEL_MAPPING = {
    "groq": "llama3-8b-8192",
    "openai": "gpt-4o-mini", 
    "anthropic": "claude-3-5-sonnet-20241022",
    "google": "gemini-2.0-flash",
    "ollama": "gemma2:9b"
}

# Available models for each provider
MODEL_OPTIONS = {
    "groq": [
        "llama3-8b-8192",
        "llama3-70b-8192", 
        "mixtral-8x7b-32768",
        "gemma-7b-it",
        "llama-3.2-11b-vision-preview",
        "llama-3.2-90b-vision-preview"
    ],
    "openai": [
        "gpt-4o-mini",
        "gpt-4o", 
        "gpt-4-turbo",
        "gpt-3.5-turbo"
    ],
    "anthropic": [
        "claude-3-5-sonnet-20241022", 
        "claude-3-opus-20240229",
        "claude-3-haiku-20240307"
    ],
    "google": [
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro"
    ],
    "ollama": [
        "qwen2.5:7b",
        "qwen2.5:14b", 
        "llama3:8b",
        "mistral:7b"
    ]
}

# Browser configuration defaults
BROWSER_CONFIG = {
    "headless": os.getenv("BROWSER_HEADLESS", "false").lower() == "true",
    "width": int(os.getenv("BROWSER_WIDTH", "1920")),
    "height": int(os.getenv("BROWSER_HEIGHT", "1080")),
    "user_agent": os.getenv("BROWSER_USER_AGENT", "Mozilla/5.0 (compatible; BrowseAnyBot/1.0)")
}

# Application settings
APP_CONFIG = {
    "host": os.getenv("WEB_UI_HOST", "127.0.0.1"),
    "port": int(os.getenv("WEB_UI_PORT", "7788")),
    "log_level": os.getenv("LOG_LEVEL", "info").upper(),
    "save_screenshots": os.getenv("SAVE_SCREENSHOTS", "true").lower() == "true",
    "screenshot_dir": os.getenv("SCREENSHOT_DIR", "./screenshots")
}
