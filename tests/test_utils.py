"""Tests for the utils module."""
import json
import pytest
from structllm.utils import (
    parse_json,
    format_validation_errors,
    deep_defaults,
    schema_to_type_hint,
)


class TestParseJson:
    def test_direct_json(self):
        result = parse_json('{"name": "test"}')
        assert result == {"name": "test"}

    def test_json_in_code_block(self):
        result = parse_json('```json\n{"name": "test"}\n```')
        assert result == {"name": "test"}

    def test_json_in_code_block_no_label(self):
        result = parse_json('```\n{"name": "test"}\n```')
        assert result == {"name": "test"}

    def test_extract_from_brackets(self):
        result = parse_json('Some text before {"name": "test"} and after')
        assert result == {"name": "test"}

    def test_extract_array_from_brackets(self):
        result = parse_json('prefix [1, 2, 3] suffix')
        assert result == [1, 2, 3]

    def test_invalid_input(self):
        result = parse_json("not json at all")
        assert result is None

    def test_empty_string(self):
        result = parse_json("")
        assert result is None

    def test_nested_json_extraction(self):
        result = parse_json('Text {"outer": {"inner": "value"}} more text')
        assert result == {"outer": {"inner": "value"}}


class TestFormatValidationErrors:
    def test_no_errors(self):
        result = format_validation_errors([])
        assert "No validation errors" in result

    def test_single_error_with_path(self):
        class MockError:
            path = ["name"]
            message = "'name' is required"

        result = format_validation_errors(MockError())
        assert "name" in result
        assert "'name' is required" in result

    def test_multiple_errors(self):
        class MockError:
            def __init__(self, path, msg):
                self.path = path
                self.message = msg

        errors = [
            MockError(["name"], "'name' is required"),
            MockError(["age"], "'age' must be integer"),
        ]
        result = format_validation_errors(errors)
        assert "2 validation error(s)" in result
        assert "name" in result
        assert "age" in result

    def test_error_without_path(self):
        class MockError:
            message = "Invalid schema"

        result = format_validation_errors(MockError())
        assert "Invalid schema" in result


class TestDeepDefaults:
    def test_object_defaults(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
                "active": {"type": "boolean"},
                "score": {"type": "number"},
            },
        }
        result = deep_defaults(schema)
        assert result == {"name": "", "age": 0, "active": False, "score": 0.0}

    def test_with_explicit_default(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "default": "Unknown"},
                "count": {"type": "integer", "default": 42},
            },
        }
        result = deep_defaults(schema)
        assert result == {"name": "Unknown", "count": 42}

    def test_array_defaults(self):
        schema = {
            "type": "array",
            "items": {"type": "string"},
        }
        result = deep_defaults(schema)
        assert result == [""]

    def test_array_no_items(self):
        schema = {"type": "array"}
        result = deep_defaults(schema)
        assert result == []

    def test_enum_default(self):
        schema = {
            "type": "string",
            "enum": ["red", "green", "blue"],
        }
        result = deep_defaults(schema)
        assert result == "red"

    def test_null_default(self):
        result = deep_defaults({"type": "null"})
        assert result is None

    def test_nested_object(self):
        schema = {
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
                            },
                        },
                    },
                },
            },
        }
        result = deep_defaults(schema)
        assert result == {
            "user": {
                "name": "",
                "address": {"city": ""},
            }
        }

    def test_anyOf_fallback(self):
        schema = {
            "anyOf": [
                {"type": "string"},
                {"type": "integer"},
            ]
        }
        result = deep_defaults(schema)
        assert result == ""  # first option

    def test_unknown_type(self):
        result = deep_defaults({"type": "weird"})
        assert result is None

    def test_empty_object(self):
        result = deep_defaults({"type": "object", "properties": {}})
        assert result == {}

    def test_minimum_as_default(self):
        schema = {"type": "integer", "minimum": 1}
        result = deep_defaults(schema)
        assert result == 1


class TestSchemaToTypeHint:
    def test_string(self):
        result = schema_to_type_hint({"type": "string"}).strip()
        assert result == "str"

    def test_integer(self):
        result = schema_to_type_hint({"type": "integer"}).strip()
        assert result == "int"

    def test_number(self):
        result = schema_to_type_hint({"type": "number"}).strip()
        assert result == "float"

    def test_boolean(self):
        result = schema_to_type_hint({"type": "boolean"}).strip()
        assert result == "bool"

    def test_null(self):
        result = schema_to_type_hint({"type": "null"}).strip()
        assert result == "None"

    def test_array(self):
        result = schema_to_type_hint({"type": "array", "items": {"type": "string"}}).strip()
        assert "List" in result
        assert "str" in result

    def test_array_no_items(self):
        result = schema_to_type_hint({"type": "array"}).strip()
        assert "List" in result
        assert "Any" in result

    def test_enum(self):
        result = schema_to_type_hint({"type": "string", "enum": ["a", "b"]}).strip()
        assert "Literal" in result
        assert "a" in result

    def test_unknown_type(self):
        result = schema_to_type_hint({"type": "any"}).strip()
        assert result == "Any"
