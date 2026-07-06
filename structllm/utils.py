"""Utility functions for StructLLM."""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Type, Union


def parse_json(text: str) -> Optional[Any]:
    """Attempt to parse JSON from a text string, trying multiple strategies.

    Strategies:
    1. Try direct JSON parsing
    2. Try extracting content between ```json and ``` markers
    3. Try extracting content between { and } or [ and ]
    4. Try common JSON repair techniques

    Args:
        text: The text string potentially containing JSON.

    Returns:
        Parsed JSON data if successful, None otherwise.
    """
    # Strategy 1: Direct parsing
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Strategy 2: Extract from code blocks
    json_block_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if json_block_match:
        try:
            return json.loads(json_block_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Strategy 3: Extract content between outermost braces/brackets
    for delimiter in ('{', '['):
        start = text.find(delimiter)
        if start == -1:
            continue
        end = text.rfind('}' if delimiter == '{' else ']')
        if end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                pass

    return None


def format_validation_errors(errors: Union[List[Any], Any]) -> str:
    """Format validation errors into a human-readable string.

    Args:
        errors: A list of validation error objects or a single error object.
                Error objects must have a `message` attribute and optionally a `path` attribute.

    Returns:
        A formatted error string.
    """
    if not isinstance(errors, list):
        errors = [errors]

    if not errors:
        return "No validation errors."

    lines: List[str] = [f"Found {len(errors)} validation error(s):"]
    for i, error in enumerate(errors, 1):
        path = getattr(error, 'path', None)
        message = getattr(error, 'message', str(error))
        if path:
            path_str = '.'.join(str(p) for p in path)
            lines.append(f"  {i}. At '{path_str}': {message}")
        else:
            lines.append(f"  {i}. {message}")

    return '\n'.join(lines)


def deep_defaults(schema: Dict[str, Any]) -> Any:
    """Generate a default value object from a JSON Schema definition.

    Recursively builds a default object based on schema types.

    Args:
        schema: The JSON Schema dictionary.

    Returns:
        A default value matching the schema structure.
    """
    schema_type = schema.get("type", "any")

    if "default" in schema:
        return schema["default"]

    if schema_type == "object":
        result: Dict[str, Any] = {}
        for prop_name, prop_schema in schema.get("properties", {}).items():
            result[prop_name] = deep_defaults(prop_schema)
        return result

    elif schema_type == "array":
        items = schema.get("items", {})
        if items:
            return [deep_defaults(items)]
        return []

    elif schema_type == "string":
        if "enum" in schema:
            return schema["enum"][0]
        return ""

    elif schema_type == "integer":
        if "minimum" in schema:
            return schema["minimum"]
        return 0

    elif schema_type == "number":
        if "minimum" in schema:
            return schema["minimum"]
        return 0.0

    elif schema_type == "boolean":
        return False

    elif schema_type == "null":
        return None

    else:
        # For anyOf, oneOf - pick first option
        if "anyOf" in schema and schema["anyOf"]:
            return deep_defaults(schema["anyOf"][0])
        if "oneOf" in schema and schema["oneOf"]:
            return deep_defaults(schema["oneOf"][0])
        return None


TYPE_MAP: Dict[str, str] = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "null": "None",
    "object": "Dict[str, Any]",
    "array": "List",
}


def schema_to_type_hint(schema: Dict[str, Any], indent: int = 0) -> str:
    """Convert a JSON Schema to a Python type hint string.

    Args:
        schema: The JSON Schema dictionary.
        indent: Current indentation level for nested types.

    Returns:
        A string representing the Python type hint.
    """
    schema_type = schema.get("type", "any")
    prefix = " " * indent

    if schema_type == "object":
        properties = schema.get("properties", {})
        if not properties:
            return f"{prefix}Dict[str, Any]"
        lines: List[str] = [f"{prefix}TypedDict('Struct', {{"] if properties else [f"{prefix}Dict[str, Any]"]
        for prop_name, prop_schema in properties.items():
            prop_type = schema_to_type_hint(prop_schema, indent + 4)
            lines.append(f"    {prop_name}: {prop_type.strip()},")
        lines.append(f"{prefix}}})")
        return '\n'.join(lines)

    elif schema_type == "array":
        items = schema.get("items", {})
        if items:
            item_type = schema_to_type_hint(items, indent).strip()
            return f"{prefix}List[{item_type}]"
        return f"{prefix}List[Any]"

    elif "enum" in schema:
        enum_values = ', '.join(repr(v) for v in schema["enum"])
        return f"{prefix}Literal[{enum_values}]"

    else:
        py_type = TYPE_MAP.get(schema_type, "Any")
        return f"{prefix}{py_type}"
