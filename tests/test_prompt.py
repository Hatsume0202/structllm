"""Tests for the prompt module."""
import json
import pytest
from structllm.prompt import PromptGenerator


class TestPromptGenerator:
    def setup_method(self):
        self.generator = PromptGenerator()
        self.schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "The person's name"},
                "age": {"type": "integer", "minimum": 0},
                "email": {"type": "string", "format": "email"},
            },
            "required": ["name", "email"],
        }

    def test_generate_contains_schema(self):
        prompt = self.generator.generate(self.schema)
        assert "JSON Schema" in prompt
        assert "name" in prompt
        assert "email" in prompt

    def test_generate_contains_format_instruction(self):
        prompt = self.generator.generate(self.schema)
        assert "valid JSON object" in prompt

    def test_generate_with_system_prompt(self):
        prompt = self.generator.generate(self.schema, system_prompt="Extract user data from text.")
        assert "Extract user data from text." in prompt

    def test_generate_with_examples(self):
        examples = [
            {"input": "John is 25", "output": {"name": "John", "age": 25, "email": "john@example.com"}},
            {"input": "Alice, alice@test.com", "output": {"name": "Alice", "email": "alice@test.com"}},
        ]
        prompt = self.generator.generate(self.schema, examples=examples)
        assert "Example 1" in prompt
        assert "Example 2" in prompt
        assert "John" in prompt
        assert "Alice" in prompt

    def test_generate_yaml_format(self):
        prompt = self.generator.generate(self.schema, output_format="yaml")
        assert "valid YAML" in prompt

    def test_generate_xml_format(self):
        prompt = self.generator.generate(self.schema, output_format="xml")
        assert "valid XML" in prompt

    def test_invalid_format(self):
        with pytest.raises(ValueError):
            self.generator.generate(self.schema, output_format="csv")

    def test_generate_includes_constraints(self):
        prompt = self.generator.generate(self.schema)
        assert "required" in prompt.lower() or "Required" in prompt

    def test_generate_user_prompt(self):
        user_prompt = self.generator.generate_user_prompt("John is 30 years old", self.schema)
        assert "John is 30 years old" in user_prompt
        assert "Required Structure" in user_prompt

    def test_generate_with_nested_schema(self):
        nested_schema = {
            "type": "object",
            "properties": {
                "user": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "address": {
                            "type": "object",
                            "properties": {
                                "city": {"type": "string"},
                                "zip": {"type": "string"},
                            },
                            "required": ["city"],
                        },
                    },
                    "required": ["name"],
                }
            },
            "required": ["user"],
        }
        prompt = self.generator.generate(nested_schema)
        assert "user" in prompt
        assert "address" in prompt
        assert "city" in prompt

    def test_generate_with_enum(self):
        enum_schema = {
            "type": "object",
            "properties": {
                "color": {
                    "type": "string",
                    "enum": ["red", "green", "blue"],
                }
            },
            "required": ["color"],
        }
        prompt = self.generator.generate(enum_schema)
        assert "red" in prompt
        assert "green" in prompt
        assert "blue" in prompt

    def test_generate_with_array_schema(self):
        array_schema = {
            "type": "object",
            "properties": {
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                }
            },
            "required": ["tags"],
        }
        prompt = self.generator.generate(array_schema)
        assert "array" in prompt.lower()

    def test_generate_output_reminder(self):
        prompt = self.generator.generate(self.schema)
        assert "required fields" in prompt or "Required" in prompt

    def test_empty_schema(self):
        prompt = self.generator.generate({"type": "object", "properties": {}})
        assert prompt is not None
        assert len(prompt) > 0
