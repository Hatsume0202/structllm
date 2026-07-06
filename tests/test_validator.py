"""Tests for the validator module."""
import json
import pytest
from structllm.validator import StructuredOutputValidator, ValidatedOutput
from structllm.llm_client import MockLLMClient


class TestStructuredOutputValidator:
    def setup_method(self):
        self.validator = StructuredOutputValidator()
        self.schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string"},
                "age": {"type": "integer"},
            },
            "required": ["name", "email"],
        }

    def test_validate_output_valid(self):
        result = self.validator.validate_output(
            '{"name": "Alice", "email": "alice@test.com"}', self.schema
        )
        assert result.is_valid is True

    def test_validate_output_invalid(self):
        result = self.validator.validate_output(
            '{"name": "Alice"}', self.schema
        )
        assert result.is_valid is False

    def test_validate_output_unparseable(self):
        result = self.validator.validate_output(
            "not json at all", self.schema
        )
        assert result.is_valid is False

    def test_validate_and_fix_valid_input(self):
        result = self.validator.validate_and_fix(
            '{"name": "Alice", "email": "alice@test.com", "age": 30}',
            self.schema,
        )
        assert result.is_valid is True
        assert result.was_fixed is False
        assert result.data["name"] == "Alice"

    def test_validate_and_fix_missing_fields(self):
        result = self.validator.validate_and_fix(
            '{"name": "Alice"}',
            self.schema,
        )
        assert result.is_valid is True
        assert result.was_fixed is True
        assert "email" in result.data

    def test_validate_and_fix_malformed_json(self):
        result = self.validator.validate_and_fix(
            "{name: 'Alice', email: 'alice@test.com'}",
            self.schema,
        )
        assert result.is_valid is True
        assert result.was_fixed is True

    def test_validate_and_fix_with_max_retries(self):
        result = self.validator.validate_and_fix(
            "totally broken input",
            self.schema,
            max_retries=2,
        )
        # Best effort - should at least return something
        assert result.data is not None

    def test_validate_and_fix_with_llm_client(self):
        llm = MockLLMClient(responses=[
            '{"name": "Fixed", "email": "fixed@test.com", "age": 25}',
        ])
        result = self.validator.validate_and_fix(
            "invalid",
            self.schema,
            llm_client=llm,
            max_retries=3,
        )
        assert result.is_valid is True
        assert result.data["name"] == "Fixed"

    def test_get_fix_suggestions_valid(self):
        suggestions = self.validator.get_fix_suggestions(
            '{"name": "Alice", "email": "a@b.com"}', self.schema
        )
        assert any("valid" in s.lower() for s in suggestions)

    def test_get_fix_suggestions_unparseable(self):
        suggestions = self.validator.get_fix_suggestions(
            "{name: 'Alice'}", self.schema
        )
        assert any(s for s in suggestions)

    def test_get_fix_suggestions_type_mismatch(self):
        suggestions = self.validator.get_fix_suggestions(
            '{"name": "Alice", "email": "a@b.com", "age": "thirty"}',
            self.schema,
        )
        assert len(suggestions) > 0

    def test_get_fix_suggestions_missing_required(self):
        suggestions = self.validator.get_fix_suggestions(
            '{"age": 30}', self.schema
        )
        assert any("required" in s.lower() for s in suggestions)

    def test_validate_and_fix_single_quotes(self):
        result = self.validator.validate_and_fix(
            "{'name': 'Bob', 'email': 'bob@test.com'}",
            self.schema,
        )
        assert result.is_valid is True

    def test_validated_output_defaults(self):
        vo = ValidatedOutput(is_valid=True, data={})
        assert vo.is_valid is True
        assert vo.was_fixed is False

    def test_complex_schema_validation(self):
        complex_schema = {
            "type": "object",
            "properties": {
                "products": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "integer"},
                            "name": {"type": "string"},
                            "price": {"type": "number"},
                        },
                        "required": ["id", "name"],
                    },
                },
            },
            "required": ["products"],
        }
        result = self.validator.validate_and_fix(
            '{"products": [{"id": 1, "name": "Widget", "price": 9.99}]}',
            complex_schema,
        )
        assert result.is_valid is True

    def test_validate_and_fix_no_repair_needed(self):
        result = self.validator.validate_and_fix(
            '{"name": "Charlie", "email": "charlie@test.com"}',
            self.schema,
        )
        assert result.is_valid is True
        assert result.was_fixed is False
