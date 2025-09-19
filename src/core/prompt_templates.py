"""Prompt templates for common browser automation tasks."""

from typing import Dict, Any

# Pre-defined prompt templates for common tasks
PROMPT_TEMPLATES = {
    "search_and_extract": """
    Search for "{query}" on {search_engine} and extract the top {num_results} results.
    For each result, extract:
    - Title
    - URL  
    - Description/Summary
    
    Return the results in {output_format} format.
    """,
    
    "data_extraction": """
    Extract {data_type} from the current webpage.
    Structure the data as {output_format} with the following fields:
    {fields}
    
    Make sure to extract all available data and handle any pagination if present.
    """,
    
    "form_automation": """
    Fill out the form on this webpage with the following information:
    {form_data}
    
    Use {interaction_style} interaction style and {validation_level} validation.
    Submit the form after filling if {auto_submit} is true.
    """,
    
    "website_navigation": """
    Navigate to {target_url} and perform the following actions:
    {actions}
    
    Goal: {navigation_goal}
    Stop when: {completion_criteria}
    """,
    
    "content_monitoring": """
    Monitor the current webpage for changes in {watch_elements}.
    Check every {check_interval} seconds for up to {max_duration} seconds.
    
    Alert when: {alert_conditions}
    Return format: {output_format}
    """,
    
    "e_commerce_task": """
    On this e-commerce website:
    1. Search for "{product_query}"
    2. Apply filters: {filters}
    3. Extract product information: {extract_fields}
    4. Sort by: {sort_criteria}
    5. Return top {num_products} products in {output_format} format
    """,
    
    "social_media_task": """
    On {platform}:
    1. Navigate to {target_section}
    2. {action_type}: {content}
    3. Extract {extract_data}
    4. Format results as {output_format}
    
    Follow platform guidelines and respect rate limits.
    """,
    
    "research_task": """
    Research topic: "{research_topic}"
    
    Steps:
    1. Search on {search_sources}
    2. Visit top {num_sources} sources
    3. Extract key information about: {research_aspects}
    4. Synthesize findings
    5. Create summary in {output_format} format
    
    Focus on: {focus_areas}
    """,
    
    "testing_task": """
    Test the website functionality:
    
    Test scenarios:
    {test_scenarios}
    
    For each scenario:
    - Execute the user flow
    - Verify expected outcomes
    - Report any issues found
    - Take screenshots of failures
    
    Return test results in {report_format} format.
    """
}


class PromptBuilder:
    """Helper class for building dynamic prompts from templates."""
    
    @staticmethod
    def build_prompt(template_name: str, **kwargs) -> str:
        """Build a prompt from a template with provided parameters.
        
        Args:
            template_name: Name of the template to use
            **kwargs: Parameters to substitute in the template
            
        Returns:
            Formatted prompt string
        """
        if template_name not in PROMPT_TEMPLATES:
            raise ValueError(f"Unknown template: {template_name}")
        
        template = PROMPT_TEMPLATES[template_name]
        
        try:
            return template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing required parameter for template '{template_name}': {e}")
    
    @staticmethod
    def get_template_parameters(template_name: str) -> list:
        """Get the required parameters for a template.
        
        Args:
            template_name: Name of the template
            
        Returns:
            List of required parameter names
        """
        if template_name not in PROMPT_TEMPLATES:
            raise ValueError(f"Unknown template: {template_name}")
        
        import re
        template = PROMPT_TEMPLATES[template_name]
        return re.findall(r'{([^}]+)}', template)
    
    @staticmethod
    def get_available_templates() -> Dict[str, Dict[str, Any]]:
        """Get all available templates with their parameters.
        
        Returns:
            Dictionary of template names and their information
        """
        result = {}
        for name, template in PROMPT_TEMPLATES.items():
            result[name] = {
                "template": template.strip(),
                "parameters": PromptBuilder.get_template_parameters(name),
                "description": template.split('\n')[1].strip() if '\n' in template else "No description"
            }
        return result


# Common parameter defaults
DEFAULT_PARAMETERS = {
    "search_engine": "google.com",
    "num_results": 5,
    "output_format": "json", 
    "interaction_style": "careful",
    "validation_level": "strict",
    "auto_submit": "false",
    "check_interval": 5,
    "max_duration": 300,
    "num_products": 10,
    "num_sources": 3,
    "report_format": "markdown"
}
