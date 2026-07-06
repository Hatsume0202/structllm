"""Tests for the schema module."""
import json
import pytest
from structllm.schema import SchemaValidator, SchemaDefinition, ValidationResult


class TestSchemaValidator:
    def test_valid_data(self):
        validator = SchemaValidator()
        schema = {
            "type": "object",
            "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
            "required": ["name"],
        }
        result = validator.validate({"name": "Alice", "age": 30}, schema)
        assert result.is_valid is True
        assert len(result.errors) == 0

    def test_invalid_data(self):
        validator = SchemaValidator()
        schema = {
            "type": "object",
            "properties": {"age": {"type": "integer"}},
            "required": ["age"],
        }
        result = validator.validate({"age": "not_a_number"}, schema)
        assert result.is_valid is False
        assert len(result.errors) > 0
        assert len(result.error_messages) > 0

    def test_missing_required_field(self):
        validator = SchemaValidator()
        schema = {
            "type": "object",
            "properties": {"name": {"type": "string"}, "email": {"type": "string"}},
            "required": ["name", "email"],
        }
        result = validator.validate({"name": "Alice"}, schema)
        assert result.is_valid is False
        assert any("email" in msg for msg in result.error_messages)

    def test_nested_schema(self):
        validator = SchemaValidator()
        schema = {
            "type": "object",
            "properties": {
                "user": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "scores": {
                            "type": "array",
                            "items": {"type": "number"},
                        },
                    },
                    "required": ["name"],
                }
            },
            "required": ["user"],
        }
        result = validator.validate(
            {"user": {"name": "Bob", "scores": [95, 87, 92]}}, schema
        )
        assert result.is_valid is True

        result = validator.validate({"user": {"name": "Bob", "scores": ["a", "b"]}}, schema)
        assert result.is_valid is False

    def test_validate_schema_valid(self):
        validator = SchemaValidator()
        schema = {
            "type": "object",
            "properties": {"name": {"type": "string"}},
        }
        result = validator.validate_schema(schema)
        assert result.is_valid is True

    def test_validate_schema_invalid(self):
        validator = SchemaValidator()
        invalid_schema = {"type": "nonexistent_type"}
        result = validator.validate_schema(invalid_schema)
        assert result.is_valid is False

    def test_bool_conversion(self):
        result = ValidationResult(is_valid=True)
        assert bool(result) is True
        result = ValidationResult(is_valid=False)
        assert bool(result) is False

    def test_empty_object_validation(self):
        validator = SchemaValidator()
        schema = {"type": "object", "properties": {}}
        result = validator.validate({}, schema)
        assert result.is_valid is True

    def test_array_validation(self):
        validator = SchemaValidator()
        schema = {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1,
        }
        result = validator.validate(["a", "b", "c"], schema)
        assert result.is_valid is True
        result = validator.validate([], schema)
        assert result.is_valid is False

    def test_enum_validation(self):
        validator = SchemaValidator()
        schema = {
            "type": "string",
            "enum": ["red", "green", "blue"],
        }
        result = validator.validate("red", schema)
        assert result.is_valid is True
        result = validator.validate("yellow", schema)
        assert result.is_valid is False


class TestSchemaDefinition:
    def test_from_dict(self):
        schema_dict = {"type": "object", "properties": {"x": {"type": "number"}}}
        sd = SchemaDefinition.from_dict(schema_dict)
        assert sd.to_dict() == schema_dict

    def test_from_json_string(self):
        json_str = '{"type": "object", "properties": {"x": {"type": "number"}}}'
        sd = SchemaDefinition.from_json(json_str)
        assert sd.to_dict() == json.loads(json_str)

    def test_from_json_file(self, tmp_path):
        schema_dict = {"type": "object", "properties": {"x": {"type": "number"}}}
        f = tmp_path / "schema.json"
        f.write_text(json.dumps(schema_dict))
        sd = SchemaDefinition.from_json_file(str(f))
        assert sd.to_dict() == schema_dict

    def test_to_json(self):
        sd = SchemaDefinition({"type": "object"})
        parsed = json.loads(sd.to_json())
        assert parsed == {"type": "object"}

    def test_to_yaml_requires_pyyaml(self):
        sd = SchemaDefinition({"type": "object"})
        try:
            import yaml
            result = sd.to_yaml()
            assert "object" in result
        except ImportError:
            with pytest.raises(ImportError):
                sd.to_yaml()

    def test_roundtrip_dict(self):
        original = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
            },
            "required": ["name"],
        }
        sd = SchemaDefinition(original)
        assert sd.to_dict() == original
