"""Integrated validation, fixing, and suggestion pipeline for StructLLM."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from structllm.schema import SchemaValidator, ValidationResult
from structllm.fixer import OutputFixer, FixerResult
from structllm.utils import format_validation_errors, deep_defaults


@dataclass
class ValidatedOutput:
    """Result of a validate-and-fix operation."""
    is_valid: bool
    data: Optional[Any] = None
    original_output: str = ""
    validation_result: Optional[ValidationResult] = None
    fix_result: Optional[FixerResult] = None
    was_fixed: bool = False


class StructuredOutputValidator:
    """Integrates validation, fixing, and suggestions into a single pipeline."""

    def __init__(self):
        self.schema_validator = SchemaValidator()
        self.output_fixer = OutputFixer()

    def validate_and_fix(
        self,
        output: str,
        schema: Dict[str, Any],
        llm_client: Optional[Any] = None,
        max_retries: int = 3,
    ) -> ValidatedOutput:
        """One-stop validation and fixing pipeline.

        Args:
            output: The raw LLM output string.
            schema: The JSON Schema to validate against.
            llm_client: Optional LLMClient for LLM-based fixing.
            max_retries: Maximum fix attempts.

        Returns:
            A ValidatedOutput with the final result.
        """
        # Step 1: Try to parse and validate directly
        from structllm.utils import parse_json
        parsed = parse_json(output)

        if parsed is not None:
            validation_result = self.schema_validator.validate(parsed, schema)
            if validation_result.is_valid:
                return ValidatedOutput(
                    is_valid=True,
                    data=parsed,
                    original_output=output,
                    validation_result=validation_result,
                )
        else:
            validation_result = None

        # Step 2: Attempt fixing
        fix_result = self.output_fixer.fix(
            output, schema, max_retries=max_retries, llm_client=llm_client
        )

        if fix_result.success:
            return ValidatedOutput(
                is_valid=True,
                data=fix_result.data,
                original_output=output,
                validation_result=self.schema_validator.validate(fix_result.data, schema)
                    if fix_result.data else None,
                fix_result=fix_result,
                was_fixed=True,
            )

        return ValidatedOutput(
            is_valid=False,
            data=fix_result.data,
            original_output=output,
            validation_result=validation_result,
            fix_result=fix_result,
            was_fixed=True,
        )

    def validate_output(self, output: str, schema: Dict[str, Any]) -> ValidationResult:
        """Quick validation of an output against a schema.

        Args:
            output: The raw output string (will attempt JSON parsing).
            schema: The JSON Schema.

        Returns:
            A ValidationResult.
        """
        from structllm.utils import parse_json
        parsed = parse_json(output)
        if parsed is None:
            return ValidationResult(
                is_valid=False,
                error_messages=["Failed to parse output as JSON"],
            )
        return self.schema_validator.validate(parsed, schema)

    def get_fix_suggestions(self, output: str, schema: Dict[str, Any]) -> List[str]:
        """Analyze output and provide human-readable fix suggestions.

        Args:
            output: The raw output string.
            schema: The target JSON Schema.

        Returns:
            A list of suggestion strings.
        """
        suggestions: List[str] = []
        parsed = None
        try:
            parsed = json.loads(output)
        except (json.JSONDecodeError, ValueError):
            suggestions.append("The output is not valid JSON. Check for syntax errors.")

            # Provide specific syntax suggestions
            if output.strip().startswith("'") or ("'" in output and '"' not in output):
                suggestions.append("Use double quotes (\") instead of single quotes (') for strings.")
            if "True" in output or "False" in output or "None" in output:
                suggestions.append("Use lowercase true/false/null instead of Python-style True/False/None.")
            if ",}" in output or ",]" in output:
                suggestions.append("Remove trailing commas before closing brackets.")

            return suggestions

        if parsed is not None:
            validation = self.schema_validator.validate(parsed, schema)
            if validation.is_valid:
                suggestions.append("The output is already valid! No fixes needed.")
                return suggestions

            for error in validation.errors:
                path = '.'.join(str(p) for p in error.path) if error.path else "root"
                suggestions.append(f"At '{path}': {error.message}")

            # Check for missing required fields
            schema_props = schema.get("properties", {})
            schema_required = set(schema.get("required", []))
            if isinstance(parsed, dict):
                missing_required = schema_required - set(parsed.keys())
                if missing_required:
                    suggestions.append(
                        f"Missing required fields: {', '.join(missing_required)}. "
                        "Consider providing default values for these fields."
                    )

                # Check for type mismatches
                for key, value in parsed.items():
                    if key in schema_props:
                        expected_type = schema_props[key].get("type")
                        if expected_type and not isinstance(value, (dict, list, str, int, float, bool, type(None))):
                            suggestions.append(
                                f"Field '{key}' has unexpected type. Expected {expected_type}."
                            )

        return suggestions
