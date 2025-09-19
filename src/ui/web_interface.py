"""Gradio web interface for Browse Any With Prompt."""

import gradio as gr
import asyncio
import logging
from typing import Optional, Dict, Any

from ..core.browser_engine import BrowserEngine
from ..core.prompt_templates import PromptBuilder, DEFAULT_PARAMETERS
from ..utils.config import PROVIDER_DISPLAY_NAMES, MODEL_OPTIONS, APP_CONFIG
from ..utils.provider_checker import ProviderChecker

logger = logging.getLogger(__name__)


class WebInterface:
    """Gradio-based web interface for browser automation."""
    
    def __init__(self):
        self.engine: Optional[BrowserEngine] = None
        self.current_provider = "groq"
        self.current_model = "llama3-8b-8192"
    
    def create_ui(self) -> gr.Blocks:
        """Create and return the Gradio interface."""
        
        # Custom CSS for better styling
        css = """
        .gradio-container {
            max-width: 1200px !important;
            margin: 0 auto !important;
        }
        .header-text {
            text-align: center;
            color: #2563eb;
            margin-bottom: 20px;
        }
        .status-box {
            padding: 10px;
            border-radius: 5px;
            margin: 5px 0;
        }
        .success {
            background-color: #d1fae5;
            border: 1px solid #10b981;
        }
        .error {
            background-color: #fee2e2;
            border: 1px solid #ef4444;
        }
        """
        
        with gr.Blocks(title="Browse Any With Prompt", css=css) as interface:
            gr.Markdown(
                "# 🚀 Browse Any With Prompt\\n"
                "### AI-powered browser automation with natural language prompts",
                elem_classes=["header-text"]
            )
            
            with gr.Tabs():
                # Main automation tab
                with gr.TabItem("🤖 Browser Automation"):
                    with gr.Row():
                        # Left column - Configuration
                        with gr.Column(scale=1):
                            gr.Markdown("### ⚙️ Configuration")
                            
                            provider_dropdown = gr.Dropdown(
                                choices=list(PROVIDER_DISPLAY_NAMES.keys()),
                                value=self.current_provider,
                                label="LLM Provider",
                                interactive=True
                            )
                            
                            model_dropdown = gr.Dropdown(
                                choices=MODEL_OPTIONS.get(self.current_provider, []),
                                value=self.current_model,
                                label="Model",
                                interactive=True
                            )
                            
                            initialize_btn = gr.Button("🔄 Initialize Engine", variant="primary")
                            status_display = gr.Textbox(
                                label="Status",
                                value="Not initialized",
                                interactive=False
                            )
                        
                        # Right column - Execution
                        with gr.Column(scale=2):
                            gr.Markdown("### 💬 Natural Language Commands")
                            
                            prompt_input = gr.Textbox(
                                label="Enter your browser task",
                                placeholder="e.g., Search Google for AI news and summarize the top 3 articles",
                                lines=3
                            )
                            
                            with gr.Row():
                                execute_btn = gr.Button("🚀 Execute", variant="primary")
                                clear_btn = gr.Button("🧹 Clear History", variant="secondary")
                            
                            result_output = gr.Textbox(
                                label="Execution Result",
                                lines=10,
                                interactive=False
                            )
                
                # Template builder tab
                with gr.TabItem("📋 Template Builder"):
                    gr.Markdown("### 🛠️ Build Prompts from Templates")
                    
                    template_dropdown = gr.Dropdown(
                        choices=list(PromptBuilder.get_available_templates().keys()),
                        label="Select Template",
                        interactive=True
                    )
                    
                    template_params = gr.JSON(
                        label="Template Parameters",
                        value=DEFAULT_PARAMETERS
                    )
                    
                    generated_prompt = gr.Textbox(
                        label="Generated Prompt",
                        lines=5,
                        interactive=False
                    )
                    
                    with gr.Row():
                        build_btn = gr.Button("🔨 Build Prompt", variant="primary")
                        use_prompt_btn = gr.Button("🎯 Use This Prompt", variant="secondary")
                
                # Provider status tab
                with gr.TabItem("🔧 Provider Status"):
                    gr.Markdown("### 🔍 LLM Provider Availability")
                    provider_status = gr.JSON(label="Provider Status")
                    check_providers_btn = gr.Button("🔄 Check All Providers", variant="primary")
                    
                    gr.Markdown("### 🚀 Quick Setup")
                    setup_info = gr.Markdown("""
                    **Groq**: ✅ Ready  
                    **Google**: ✅ Ready  
                    **Ollama**: ❓ Check if running (`ollama serve`)  
                    **OpenAI**: ⚠️ Add API key  
                    **Anthropic**: ⚠️ Add API key  
                    """)
                
                # Session info tab
                with gr.TabItem("📊 Session Info"):
                    session_info = gr.JSON(label="Session Information")
                    refresh_info_btn = gr.Button("🔄 Refresh Info")
            
            # Event handlers
            def update_models(provider):
                self.current_provider = provider
                models = MODEL_OPTIONS.get(provider, [])
                self.current_model = models[0] if models else ""
                return gr.Dropdown(choices=models, value=self.current_model)
            
            def initialize_engine(provider, model):
                """Initialize the browser engine."""
                try:
                    self.current_provider = provider
                    self.current_model = model
                    self.engine = BrowserEngine(provider, model)
                    
                    # Run async initialization
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(self.engine.initialize())
                    loop.close()
                    
                    if result["status"] == "success":
                        return f"✅ {result['message']}"
                    else:
                        return f"❌ {result['message']}"
                        
                except Exception as e:
                    logger.error(f"Error initializing engine: {e}")
                    return f"❌ Initialization failed: {str(e)}"
            
            def execute_prompt(prompt):
                """Execute a browser automation prompt."""
                if not self.engine:
                    return "❌ Please initialize the engine first"
                
                if not prompt.strip():
                    return "❌ Please enter a prompt"
                
                try:
                    # Run async execution
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(self.engine.execute_prompt(prompt))
                    loop.close()
                    
                    if result["status"] == "success":
                        return f"✅ Task completed!\\n\\nResult: {result['result']['summary']}\\nTimestamp: {result['timestamp']}"
                    else:
                        return f"❌ Task failed: {result['message']}"
                        
                except Exception as e:
                    logger.error(f"Error executing prompt: {e}")
                    return f"❌ Execution failed: {str(e)}"
            
            def clear_session():
                """Clear the session history."""
                if self.engine:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.engine.clear_session())
                    loop.close()
                    return "🧹 Session history cleared"
                return "ℹ️ No active session to clear"
            
            def build_template_prompt(template_name, params):
                """Build a prompt from template and parameters."""
                try:
                    if not template_name:
                        return "Please select a template"
                    
                    prompt = PromptBuilder.build_prompt(template_name, **params)
                    return prompt
                except Exception as e:
                    return f"Error building prompt: {str(e)}"
            
            def get_session_info():
                """Get current session information."""
                if self.engine:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    info = loop.run_until_complete(self.engine.get_session_info())
                    loop.close()
                    return info
                return {"status": "No active session"}
            
            def check_all_providers():
                """Check availability of all LLM providers."""
                try:
                    status = ProviderChecker.check_all_providers()
                    return status
                except Exception as e:
                    logger.error(f"Error checking providers: {e}")
                    return {"error": f"Failed to check providers: {str(e)}"}
            
            # Wire up event handlers
            provider_dropdown.change(
                update_models,
                inputs=[provider_dropdown],
                outputs=[model_dropdown]
            )
            
            initialize_btn.click(
                initialize_engine,
                inputs=[provider_dropdown, model_dropdown],
                outputs=[status_display]
            )
            
            execute_btn.click(
                execute_prompt,
                inputs=[prompt_input],
                outputs=[result_output]
            )
            
            clear_btn.click(
                clear_session,
                outputs=[result_output]
            )
            
            build_btn.click(
                build_template_prompt,
                inputs=[template_dropdown, template_params],
                outputs=[generated_prompt]
            )
            
            use_prompt_btn.click(
                lambda prompt: prompt,
                inputs=[generated_prompt],
                outputs=[prompt_input]
            )
            
            refresh_info_btn.click(
                get_session_info,
                outputs=[session_info]
            )
            
            check_providers_btn.click(
                check_all_providers,
                outputs=[provider_status]
            )
        
        return interface
    
    def launch(self, host: str = None, port: int = None, share: bool = False):
        """Launch the web interface.
        
        Args:
            host: Host to bind to
            port: Port to listen on
            share: Whether to create a public link
        """
        host = host or APP_CONFIG["host"]
        port = port or APP_CONFIG["port"]
        
        interface = self.create_ui()
        interface.queue().launch(
            server_name=host,
            server_port=port,
            share=share
        )
