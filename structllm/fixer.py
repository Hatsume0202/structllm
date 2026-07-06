"""Output fixing for malformed LLM responses."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple, Type, Union

from structllm.schema import SchemaValidator, ValidationResult
from structllm.utils import deep_defaults, parse_json


@dataclass
class FixerResult:
    """Result of an output fix operation."""
    success: bool
    data: Optional[Any] = None
    raw_output: str = ""
    attempts: int = 0
    errors: List[str] = field(default_factory=list)


class JsonRepair:
    """Utility class for repairing malformed JSON strings."""

    @staticmethod
    def repair_json(text: str) -> str:
        """Attempt to repair a malformed JSON string.

        Handles:
        - Single quotes instead of double quotes
        - Missing quotes around keys
        - Trailing commas
        - Comments (// and /* */)
        - Unquoted string values (treats as strings)
        - Truncated JSON (attempts best-effort repair)

        Args:
            text: The malformed JSON string.

        Returns:
            A repaired JSON string, or the original if repair fails.
        """
        if not text or not isinstance(text, str):
            return text

        original = text
        text = text.strip()

        # Remove markdown code blocks
        text = re.sub(r'^```(?:json)?\s*', '', text)
        text = re.sub(r'\s*```$', '', text)

        # Remove single-line and multi-line comments
        text = re.sub(r'//[^\n]*', '', text)
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)

        # Handle trailing commas before closing brackets
        text = re.sub(r',\s*([}\]])', r'\1', text)

        # Wrap unquoted keys with double quotes
        # Match patterns like {key: value} or {key: { or ,key: value
        text = re.sub(r'([{,]\s*)(\w[\w\d_]*)(?=\s*:)', r'\1"\2"', text)

        # Replace single quotes with double quotes (but not inside already-quoted strings)
        # Simple approach: replace all single quotes used as string delimiters
        # This is a best-effort heuristic
        result_parts = []
        in_double_string = False
        in_single_string = False
        escape_next = False

        for char in text:
            if escape_next:
                escape_next = False
                result_parts.append(char)
                continue

            if char == '\\':
                escape_next = True
                result_parts.append(char)
                continue

            if char == '"' and not in_single_string:
                in_double_string = not in_double_string
                result_parts.append(char)
                continue

            if char == "'" and not in_double_string:
                in_single_string = not in_single_string
                result_parts.append('"')
                continue

            result_parts.append(char)

        text = ''.join(result_parts)

        # Fix boolean and null values that might be unquoted
        text = re.sub(r'(?<=:)\s*True\s*([,}\]])', r' true \1', text)
        text = re.sub(r'(?<=:)\s*False\s*([,}\]])', r' false \1', text)
        text = re.sub(r'(?<=:)\s*None\s*([,}\]])', r' null \1', text)
        text = re.sub(r'(?<=:)\s*true\s*([,}\]])', r' true \1', text)
        text = re.sub(r'(?<=:)\s*false\s*([,}\]])', r' false \1', text)
        text = re.sub(r'(?<=:)\s*null\s*([,}\]])', r' null \1', text)

        # Fix Python-style boolean casing
        text = re.sub(r'(?<=:)\s*True\b', ' true', text)
        text = re.sub(r'(?<=:)\s*False\b', ' false', text)
        text = re.sub(r'(?<=:)\s*None\b', ' null', text)

        # Remove trailing commas in arrays/objects more aggressively
        text = re.sub(r',\s*([}\]])', r'\1', text)

        # Check if we have something parseable
        try:
            json.loads(text)
            return text
        except json.JSONDecodeError:
            # One more try: ensure the text starts with { or [ and ends with } or ]
            text = text.strip()
            if text and text[0] in ('{', '[') and text[-1] not in ('}', ']'):
                # Try to find the right closing bracket
                if text[0] == '{':
                    text += '}'
                elif text[0] == '[':
                    text += ']'
                try:
                    json.loads(text)
                    return text
                except json.JSONDecodeError:
                    pass

            return original

    @staticmethod
    def try_parse_json(text: str) -> Optional[Any]:
        """Try to parse text as JSON, applying repairs if needed.

        Args:
            text: The text to parse as JSON.

        Returns:
            Parsed JSON data, or None if parsing fails.
        """
        repaired = JsonRepair.repair_json(text)
        try:
            return json.loads(repaired)
        except (json.JSONDecodeError, ValueError):
            return parse_json(text)


class OutputFixer:
    """Fixes malformed LLM outputs to conform to a JSON Schema."""

    def __init__(self):
        self.validator = SchemaValidator()

    def fix(
        self,
        raw_output: str,
        schema: Dict[str, Any],
        max_retries: int = 3,
        llm_client: Optional[Any] = None,
    ) -> FixerResult:
        """Attempt to fix a malformed output to conform to the given schema.

        Fix strategies (in order):
        1. Parse JSON directly
        2. Repair JSON syntax (JsonRepair)
        3. If llm_client provided, ask LLM to fix
        4. Fill missing fields with defaults
        5. Attempt type coercion

        Args:
            raw_output: The raw string output from an LLM.
            schema: The JSON Schema to validate against.
            max_retries: Maximum number of fix attempts.
            llm_client: Optional LLMClient instance for LLM-based fixing.

        Returns:
            A FixerResult with the fixed data and status.
        """
        errors: List[str] = []
        current_text = raw_output

        for attempt in range(max_retries):
            # Strategy 1: Try to parse as JSON
            parsed = self._try_parse(current_text)
            if parsed is not None:
                # Strategy 1a: Validate directly
                result = self.validator.validate(parsed, schema)
                if result.is_valid:
                    return FixerResult(
                        success=True,
                        data=parsed,
                        raw_output=raw_output,
                        attempts=attempt + 1,
                    )

                # Strategy 4: Fill missing fields
                filled = self._fill_missing_fields(parsed, schema)
                if filled != parsed:
                    result = self.validator.validate(filled, schema)
                    if result.is_valid:
                        return FixerResult(
                            success=True,
                            data=filled,
                            raw_output=raw_output,
                            attempts=attempt + 1,
                        )
                    parsed = filled

                # Strategy 5: Type coercion
                coerced = self._coerce_types(parsed, schema)
                if coerced != parsed:
                    result = self.validator.validate(coerced, schema)
                    if result.is_valid:
                        return FixerResult(
                            success=True,
                            data=coerced,
                            raw_output=raw_output,
                            attempts=attempt + 1,
                        )
                    parsed = coerced

                errors = result.error_messages
                current_text = json.dumps(parsed)

            # Strategy 2: Repair JSON syntax
            if parsed is None or errors:
                repaired = JsonRepair.repair_json(current_text)
                if repaired != current_text:
                    current_text = repaired
                    continue

            # Strategy 3: Use LLM client to fix
            if llm_client is not None and (parsed is None or errors):
                fix_prompt = self._build_fix_prompt(current_text, schema, errors)
                llm_result = llm_client.generate(fix_prompt, schema=schema)
                if llm_result.structured_data is not None:
                    result = self.validator.validate(llm_result.structured_data, schema)
                    if result.is_valid:
                        return FixerResult(
                            success=True,
                            data=llm_result.structured_data,
                            raw_output=raw_output,
                            attempts=attempt + 1,
                        )
                if llm_result.text:
                    current_text = llm_result.text
                    continue

            # If we couldn't make progress, break
            break

        # Final attempt: return default values
        defaults = deep_defaults(schema)
        result = self.validator.validate(defaults, schema)
        return FixerResult(
            success=result.is_valid,
            data=defaults if result.is_valid else None,
            raw_output=raw_output,
            attempts=max_retries,
            errors=errors if not result.is_valid else [],
        )

    def _try_parse(self, text: str) -> Optional[Any]:
        """Try multiple strategies to parse text as JSON."""
        # Direct parse
        try:
            return json.loads(text)
        except (json.JSONDecodeError, ValueError):
            pass

        # Try JsonRepair
        result = JsonRepair.try_parse_json(text)
        if result is not None:
            return result

        # Try parse_json utility
        return parse_json(text)

    def _fill_missing_fields(self, data: Any, schema: Dict[str, Any]) -> Any:
        """Fill missing fields in data based on schema defaults.

        Recursively adds default values for missing properties.
        """
        if not isinstance(data, dict) or schema.get("type") != "object":
            return data

        result = dict(data)
        properties = schema.get("properties", {})
        required = set(schema.get("required", []))

        for prop_name, prop_schema in properties.items():
            if prop_name not in result:
                if prop_name in required or "default" in prop_schema:
                    result[prop_name] = deep_defaults(prop_schema)
            elif isinstance(result[prop_name], dict) and prop_schema.get("type") == "object":
                result[prop_name] = self._fill_missing_fields(
                    result[prop_name], prop_schema
                )
            elif isinstance(result[prop_name], list) and prop_schema.get("type") == "array":
                items_schema = prop_schema.get("items", {})
                result[prop_name] = [
                    self._fill_missing_fields(item, items_schema)
                    if isinstance(item, dict)
                    else item
                    for item in result[prop_name]
                ]

        return result

    def _coerce_types(self, data: Any, schema: Dict[str, Any]) -> Any:
        """Attempt to coerce values to match schema types.

        Handles:
        - String "123" -> integer 123
        - String "true"/"false" -> boolean
        - Integer 123 -> string "123"
        - Number 3.14 -> string "3.14"
        """
        if isinstance(data, dict) and schema.get("type") == "object":
            result = dict(data)
            properties = schema.get("properties", {})
            for key, value in data.items():
                if key in properties:
                    result[key] = self._coerce_types(value, properties[key])
            return result

        if isinstance(data, list) and schema.get("type") == "array":
            items_schema = schema.get("items", {})
            return [self._coerce_types(item, items_schema) for item in data]

        target_type = schema.get("type")

        # String -> number/integer
        if target_type in ("number", "integer") and isinstance(data, str):
            try:
                val = float(data) if target_type == "number" else int(float(data))
                return val
            except (ValueError, TypeError):
                pass

        # String -> boolean
        if target_type == "boolean" and isinstance(data, str):
            if data.lower() in ("true", "yes", "1"):
                return True
            if data.lower() in ("false", "no", "0"):
                return False

        # Integer -> number (widening)
        if target_type == "number" and isinstance(data, int):
            return float(data)

        # Number -> string
        if target_type == "string" and isinstance(data, (int, float)):
            return str(data)

        # Boolean -> string
        if target_type == "string" and isinstance(data, bool):
            return "true" if data else "false"

        # Integer -> string
        if target_type == "string" and isinstance(data, int):
            return str(data)

        return data

    def _build_fix_prompt(
        self,
        text: str,
        schema: Dict[str, Any],
        errors: List[str],
    ) -> str:
        """Build a prompt asking an LLM to fix malformed output.

        Args:
            text: The malformed text.
            schema: The target JSON Schema.
            errors: List of validation errors.

        Returns:
            A prompt string for the LLM.
        """
        error_text = "\n".join(f"- {e}" for e in errors)
        return f"""Fix the following JSON to match the given schema.

Schema:
```json
{json.dumps(schema, indent=2)}
```

Malformed JSON:
```json
{text}
```

Validation errors:
{error_text}

Please return ONLY the corrected JSON object, with no additional text."""
