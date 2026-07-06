"""Tests for the fixer module."""
import json
import pytest
from structllm.fixer import OutputFixer, JsonRepair, FixerResult
from structllm.schema import SchemaValidator


class TestJsonRepair:
    def test_repair_trailing_comma(self):
        result = JsonRepair.repair_json('{"name": "John", "age": 30,}')
        parsed = json.loads(result)
        assert parsed == {"name": "John", "age": 30}

    def test_repair_single_quotes(self):
        result = JsonRepair.repair_json("{'name': 'John', 'age': 30}")
        parsed = json.loads(result)
        assert parsed == {"name": "John", "age": 30}

    def test_repair_unquoted_keys(self):
        result = JsonRepair.repair_json("{name: 'John', age: 30}")
        parsed = json.loads(result)
        assert parsed == {"name": "John", "age": 30}

    def test_repair_remove_comments(self):
        result = JsonRepair.repair_json('{"name": "John" /* comment */, "age": 30}')
        parsed = json.loads(result)
        assert parsed == {"name": "John", "age": 30}

    def test_repair_remove_line_comments(self):
        result = JsonRepair.repair_json('{\n// this is a comment\n"name": "John"\n}')
        parsed = json.loads(result)
        assert parsed == {"name": "John"}

    def test_repair_remove_code_block(self):
        result = JsonRepair.repair_json('```json\n{"name": "John"}\n```')
        parsed = json.loads(result)
        assert parsed == {"name": "John"}

    def test_repair_boolean_values(self):
        result = JsonRepair.repair_json('{"active": True, "done": False}')
        parsed = json.loads(result)
        assert parsed == {"active": True, "done": False}

    def test_repair_none_values(self):
        result = JsonRepair.repair_json('{"value": None}')
        parsed = json.loads(result)
        assert parsed == {"value": None}

    def test_repair_trailing_comma_array(self):
        result = JsonRepair.repair_json('{"items": [1, 2, 3,]}')
        parsed = json.loads(result)
        assert parsed == {"items": [1, 2, 3]}

    def test_valid_json_unchanged(self):
        valid = '{"name": "John"}'
        result = JsonRepair.repair_json(valid)
        assert json.loads(result) == {"name": "John"}

    def test_try_parse_json(self):
        result = JsonRepair.try_parse_json("{name: 'John'}")
        assert result == {"name": "John"}

    def test_try_parse_valid(self):
        result = JsonRepair.try_parse_json('{"name": "John"}')
        assert result == {"name": "John"}

    def test_try_parse_invalid(self):
        result = JsonRepair.try_parse_json("not json at all")
        assert result is None

    def test_repair_empty_string(self):
        assert JsonRepair.repair_json("") == ""


class TestOutputFixer:
    def setup_method(self):
        self.fixer = OutputFixer()
        self.schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
                "email": {"type": "string"},
            },
            "required": ["name", "email"],
        }

    def test_fix_valid_json(self):
        result = self.fixer.fix('{"name": "Alice", "age": 30, "email": "alice@test.com"}', self.schema)
        assert result.success is True
        assert result.data["name"] == "Alice"
        assert result.attempts == 1

    def test_fix_missing_required_field(self):
        result = self.fixer.fix('{"name": "Alice"}', self.schema)
        assert result.data is not None
        assert "email" in result.data

    def test_fix_missing_optional_field(self):
        result = self.fixer.fix('{"name": "Alice", "email": "a@b.com"}', self.schema)
        assert result.success is True
        assert result.data["name"] == "Alice"

    def test_fix_single_quotes(self):
        result = self.fixer.fix("{'name': 'Alice', 'email': 'a@b.com'}", self.schema)
        assert result.success is True
        assert result.data["name"] == "Alice"

    def test_fix_unquoted_keys(self):
        result = self.fixer.fix("{name: 'Alice', email: 'a@b.com'}", self.schema)
        assert result.success is True
        assert result.data["name"] == "Alice"

    def test_fix_type_coercion_string_to_int(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
            },
            "required": ["name", "age"],
        }
        result = self.fixer.fix('{"name": "Bob", "age": "25"}', schema)
        assert result.success is True
        assert isinstance(result.data["age"], int)
        assert result.data["age"] == 25

    def test_fix_type_coercion_string_to_boolean(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "active": {"type": "boolean"},
            },
            "required": ["name", "active"],
        }
        result = self.fixer.fix('{"name": "Bob", "active": "true"}', schema)
        assert result.success is True
        assert result.data["active"] is True

    def test_fix_with_defaults(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "default": "Unknown"},
                "count": {"type": "integer", "default": 0},
            },
            "required": ["name"],
        }
        result = self.fixer.fix('{"count": 5}', schema)
        assert result.success is True
        assert result.data["name"] == "Unknown"
        assert result.data["count"] == 5

    def test_fix_trailing_comma(self):
        result = self.fixer.fix('{"name": "Alice", "email": "a@b.com",}', self.schema)
        assert result.success is True
        assert result.data["name"] == "Alice"

    def test_fix_code_block(self):
        result = self.fixer.fix('```json\n{"name": "Alice", "email": "a@b.com"}\n```', self.schema)
        assert result.success is True

    def test_fix_completely_invalid(self):
        result = self.fixer.fix("this is completely invalid", self.schema)
        # Should return best effort (defaults)
        assert result.data is not None

    def test_fix_with_mock_llm(self):
        from structllm.llm_client import MockLLMClient
        llm = MockLLMClient(responses=['{"name": "Fixed", "email": "fixed@test.com"}'])
        result = self.fixer.fix("invalid", self.schema, llm_client=llm)
        assert result.success is True
        assert result.data["name"] == "Fixed"

    def test_fix_fill_missing_nested(self):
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
                                "zip": {"type": "string"},
                            },
                            "required": ["city"],
                        },
                    },
                    "required": ["name", "address"],
                }
            },
            "required": ["user"],
        }
        result = self.fixer.fix('{"user": {"name": "Alice"}}', schema)
        assert result.success is True
        assert "address" in result.data["user"]

    def test_attempts_count(self):
        result = self.fixer.fix('{"name": "Alice", "email": "a@b.com"}', self.schema)
        assert result.attempts >= 1

    def test_fixer_result_bool(self):
        r = FixerResult(success=True, data={})
        assert r.success is True

    def test_validate_after_fix(self):
        result = self.fixer.fix('{"name": "Alice", "email": "a@b.com", "age": 30}', self.schema)
        validator = SchemaValidator()
        vr = validator.validate(result.data, self.schema)
        assert vr.is_valid is True
