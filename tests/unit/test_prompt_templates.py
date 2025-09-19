"""Unit tests for prompt templates and builder."""

import pytest
from src.core.prompt_templates import PromptBuilder, PROMPT_TEMPLATES, DEFAULT_PARAMETERS


class TestPromptBuilder:
    """Test cases for PromptBuilder class."""
    
    def test_build_search_prompt(self):
        """Test building a search prompt."""
        prompt = PromptBuilder.build_prompt(
            "search_and_extract",
            query="Python tutorials",
            search_engine="google.com",
            num_results=5,
            output_format="json"
        )
        
        assert "Python tutorials" in prompt
        assert "google.com" in prompt
        assert "5" in prompt
        assert "json" in prompt
    
    def test_build_prompt_missing_parameter(self):
        """Test building prompt with missing required parameter."""
        with pytest.raises(ValueError, match="Missing required parameter"):
            PromptBuilder.build_prompt("search_and_extract", query="test")
    
    def test_build_prompt_unknown_template(self):
        """Test building prompt with unknown template."""
        with pytest.raises(ValueError, match="Unknown template"):
            PromptBuilder.build_prompt("nonexistent_template")
    
    def test_get_template_parameters(self):
        """Test extracting template parameters."""
        params = PromptBuilder.get_template_parameters("search_and_extract")
        
        expected_params = ["query", "search_engine", "num_results", "output_format"]
        for param in expected_params:
            assert param in params
    
    def test_get_template_parameters_unknown_template(self):
        """Test getting parameters for unknown template."""
        with pytest.raises(ValueError, match="Unknown template"):
            PromptBuilder.get_template_parameters("nonexistent_template")
    
    def test_get_available_templates(self):
        """Test getting all available templates."""
        templates = PromptBuilder.get_available_templates()
        
        assert isinstance(templates, dict)
        assert len(templates) > 0
        
        # Check that all template names are present
        for template_name in PROMPT_TEMPLATES.keys():
            assert template_name in templates
            assert "template" in templates[template_name]
            assert "parameters" in templates[template_name]
            assert "description" in templates[template_name]
    
    def test_data_extraction_template(self):
        """Test data extraction template building."""
        prompt = PromptBuilder.build_prompt(
            "data_extraction",
            data_type="product prices",
            output_format="json",
            fields="name, price, description"
        )
        
        assert "product prices" in prompt
        assert "json" in prompt
        assert "name, price, description" in prompt
    
    def test_form_automation_template(self):
        """Test form automation template building."""
        form_data = {
            "name": "John Doe",
            "email": "john@example.com"
        }
        
        prompt = PromptBuilder.build_prompt(
            "form_automation",
            form_data=str(form_data),
            interaction_style="careful",
            validation_level="strict",
            auto_submit="false"
        )
        
        assert "John Doe" in prompt
        assert "careful" in prompt
        assert "strict" in prompt
    
    def test_e_commerce_template(self):
        """Test e-commerce task template building."""
        prompt = PromptBuilder.build_prompt(
            "e_commerce_task",
            product_query="wireless headphones",
            filters="price < $100",
            extract_fields="name, price, rating",
            sort_criteria="price",
            num_products=10,
            output_format="json"
        )
        
        assert "wireless headphones" in prompt
        assert "price < $100" in prompt
        assert "name, price, rating" in prompt
    
    def test_template_parameters_extraction(self):
        """Test that parameter extraction works for all templates."""
        for template_name in PROMPT_TEMPLATES.keys():
            params = PromptBuilder.get_template_parameters(template_name)
            assert isinstance(params, list)
            
            # Verify parameters can be found in the template
            template = PROMPT_TEMPLATES[template_name]
            for param in params:
                assert f"{{{param}}}" in template


class TestDefaultParameters:
    """Test cases for default parameters."""
    
    def test_default_parameters_exist(self):
        """Test that default parameters are defined."""
        assert isinstance(DEFAULT_PARAMETERS, dict)
        assert len(DEFAULT_PARAMETERS) > 0
    
    def test_default_parameters_types(self):
        """Test that default parameters have correct types."""
        assert isinstance(DEFAULT_PARAMETERS.get("num_results"), int)
        assert isinstance(DEFAULT_PARAMETERS.get("output_format"), str)
        assert isinstance(DEFAULT_PARAMETERS.get("search_engine"), str)
