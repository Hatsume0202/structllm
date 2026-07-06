"""JSON Schema validation and schema definition management for StructLLM."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import jsonschema
from jsonschema import ValidationError


@dataclass
class ValidationResult:
    """Result of a schema validation operation."""
    is_valid: bool
    errors: List[ValidationError] = field(default_factory=list)
    error_messages: List[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.is_valid


class SchemaValidator:
    """Validates data against JSON Schema using the jsonschema library."""

    def validate(self, data: Any, schema: Dict[str, Any]) -> ValidationResult:
        """Validate data against a JSON schema.

        Args:
            data: The data to validate.
            schema: The JSON Schema dictionary.

        Returns:
            A ValidationResult with is_valid, errors, and error_messages.
        """
        validator = jsonschema.Draft7Validator(schema)
        errors = list(validator.iter_errors(data))
        if errors:
            return ValidationResult(
                is_valid=False,
                errors=errors,
                error_messages=[e.message for e in errors],
            )
        return ValidationResult(is_valid=True)

    def validate_schema(self, schema: Dict[str, Any]) -> ValidationResult:
        """Check if a schema definition itself is valid JSON Schema.

        Args:
            schema: The JSON Schema dictionary to validate.

        Returns:
            A ValidationResult indicating schema validity.
        """
        try:
            jsonschema.Draft7Validator.check_schema(schema)
            return ValidationResult(is_valid=True)
        except jsonschema.SchemaError as e:
            return ValidationResult(
                is_valid=False,
                errors=[e],
                error_messages=[str(e)],
            )


class SchemaDefinition:
    """Encapsulates a JSON Schema definition with load/export capabilities."""

    def __init__(self, schema: Dict[str, Any]):
        """Initialize with a schema dictionary.

        Args:
            schema: The JSON Schema dictionary.
        """
        self._schema = schema

    @classmethod
    def from_dict(cls, schema: Dict[str, Any]) -> SchemaDefinition:
        """Create a SchemaDefinition from a dictionary."""
        return cls(schema)

    @classmethod
    def from_json(cls, json_str: str) -> SchemaDefinition:
        """Create a SchemaDefinition from a JSON string."""
        return cls(json.loads(json_str))

    @classmethod
    def from_json_file(cls, filepath: str) -> SchemaDefinition:
        """Load schema from a JSON file.

        Args:
            filepath: Path to a JSON file containing the schema.

        Returns:
            A SchemaDefinition instance.
        """
        with open(filepath, "r", encoding="utf-8") as f:
            return cls(json.load(f))

    @classmethod
    def from_yaml_file(cls, filepath: str) -> SchemaDefinition:
        """Load schema from a YAML file.

        Args:
            filepath: Path to a YAML file containing the schema.

        Returns:
            A SchemaDefinition instance.

        Requires: pyyaml to be installed.
        """
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML is required to load YAML files. Install with: pip install structllm[yaml]")
        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            return cls(data)

    def to_dict(self) -> Dict[str, Any]:
        """Export schema as a dictionary."""
        return dict(self._schema)

    def to_json(self, indent: int = 2) -> str:
        """Export schema as a JSON string.

        Args:
            indent: Number of spaces for indentation.

        Returns:
            JSON string representation.
        """
        return json.dumps(self._schema, indent=indent, ensure_ascii=False)

    def to_yaml(self) -> str:
        """Export schema as a YAML string.

        Returns:
            YAML string representation.

        Requires: pyyaml to be installed.
        """
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML is required to export YAML. Install with: pip install structllm[yaml]")
        return yaml.dump(self._schema, default_flow_style=False, allow_unicode=True)
