"""Prompt generation for structured LLM output."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional


class PromptGenerator:
    """Generates prompt templates that guide LLMs to produce structured outputs."""

    FORMAT_INSTRUCTIONS = {
        "json": "Respond ONLY with a valid JSON object. Do not include any other text, explanation, or markdown formatting.",
        "yaml": "Respond ONLY with valid YAML. Do not include any other text, explanation, or markdown formatting.",
        "xml": "Respond ONLY with valid XML. Do not include any other text, explanation, or markdown formatting.",
    }

    def generate(
        self,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        examples: Optional[List[Dict[str, Any]]] = None,
        output_format: str = "json",
    ) -> str:
        """Generate a complete system prompt for structured LLM output.

        Args:
            schema: The JSON Schema defining the expected output structure.
            system_prompt: Optional user-provided system prompt describing the task.
            examples: Optional list of example input/output pairs for few-shot learning.
                     Each example should be a dict with "input" and "output" keys.
            output_format: The desired output format. One of "json", "yaml", "xml".

        Returns:
            A complete prompt string ready to send to an LLM.
        """
        if output_format not in self.FORMAT_INSTRUCTIONS:
            raise ValueError(f"Unsupported output format: {output_format}. Choose from: {', '.join(self.FORMAT_INSTRUCTIONS.keys())}")

        parts: List[str] = []

        # System instruction
        if system_prompt:
            parts.append(f"# Task\n{system_prompt}\n")

        # Output format instruction
        parts.append(f"# Output Format\n{self.FORMAT_INSTRUCTIONS[output_format]}\n")

        # Schema definition
        parts.append("# JSON Schema\nYou MUST structure your response according to the following JSON Schema:\n")
        parts.append("```json")
        parts.append(json.dumps(schema, indent=2, ensure_ascii=False))
        parts.append("```\n")

        # Schema constraints summary
        parts.append("# Schema Constraints\n")
        constraints = self._describe_constraints(schema)
        if constraints:
            parts.append(constraints + "\n")

        # Few-shot examples
        if examples:
            parts.append("# Examples\nHere are example inputs with the expected structured outputs:\n")
            for i, example in enumerate(examples, 1):
                parts.append(f"## Example {i}")
                if "input" in example:
                    parts.append("### Input")
                    parts.append(str(example["input"]))
                if "output" in example:
                    parts.append("### Expected Output")
                    parts.append("```json")
                    parts.append(json.dumps(example["output"], indent=2, ensure_ascii=False))
                    parts.append("```")
            parts.append("")

        # Final reminder
        parts.append("# Important\n- Output ONLY the structured data in the specified format.")
        parts.append("- Do NOT include any explanations, markdown code blocks, or additional text.")
        parts.append("- Ensure all required fields are present.")
        parts.append("- Ensure all values match their specified types.\n")

        return "\n".join(parts)

    def generate_user_prompt(self, user_input: str, schema: Dict[str, Any]) -> str:
        """Generate a user prompt that incorporates user input with schema guidance.

        Args:
            user_input: The user's natural language input.
            schema: The JSON Schema defining the expected output structure.

        Returns:
            A formatted user prompt string.
        """
        parts: List[str] = [
            "Please process the following input and return the result structured according to the schema.",
            "",
            "## User Input",
            user_input,
            "",
            "## Required Structure",
            "Your response MUST follow this structure:",
            json.dumps(self._schema_to_structure_guide(schema), indent=2, ensure_ascii=False),
        ]
        return "\n".join(parts)

    def _describe_constraints(self, schema: Dict[str, Any], indent: str = "") -> str:
        """Describe schema constraints in natural language."""
        lines: List[str] = []
        schema_type = schema.get("type", "any")

        if schema_type == "object":
            properties = schema.get("properties", {})
            required = set(schema.get("required", []))

            if not properties:
                lines.append(f"{indent}- A JSON object with any properties.")
            else:
                lines.append(f"{indent}- A JSON object with the following fields:")
                for prop_name, prop_schema in properties.items():
                    req = " (required)" if prop_name in required else " (optional)"
                    prop_type = prop_schema.get("type", "any")
                    desc = prop_schema.get("description", "")
                    lines.append(f"{indent}  - `{prop_name}`: {prop_type}{req}")
                    if desc:
                        lines.append(f"{indent}    - Description: {desc}")
                    # Recursively describe nested objects
                    if prop_type == "object" and "properties" in prop_schema:
                        nested = self._describe_constraints(prop_schema, indent + "    ")
                        if nested:
                            lines.append(nested)

        elif schema_type == "array":
            items = schema.get("items", {})
            lines.append(f"{indent}- An array of items.")
            if items:
                lines.append(f"{indent}- Each item must conform to:")
                item_desc = self._describe_constraints(items, indent + "  ")
                if item_desc:
                    lines.append(item_desc)
            min_items = schema.get("minItems")
            max_items = schema.get("maxItems")
            if min_items is not None:
                lines.append(f"{indent}- Minimum items: {min_items}")
            if max_items is not None:
                lines.append(f"{indent}- Maximum items: {max_items}")

        elif "enum" in schema:
            values = schema["enum"]
            lines.append(f"{indent}- One of: {', '.join(repr(v) for v in values)}")

        # Add constraints
        if "minimum" in schema:
            lines.append(f"{indent}- Minimum value: {schema['minimum']}")
        if "maximum" in schema:
            lines.append(f"{indent}- Maximum value: {schema['maximum']}")
        if "minLength" in schema:
            lines.append(f"{indent}- Minimum length: {schema['minLength']}")
        if "maxLength" in schema:
            lines.append(f"{indent}- Maximum length: {schema['maxLength']}")
        if "pattern" in schema:
            lines.append(f"{indent}- Pattern: {schema['pattern']}")

        return "\n".join(lines)

    def _schema_to_structure_guide(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Convert schema to a structure guide with placeholder values."""
        schema_type = schema.get("type", "any")

        if schema_type == "object":
            result: Dict[str, Any] = {}
            properties = schema.get("properties", {})
            for prop_name, prop_schema in properties.items():
                result[prop_name] = self._schema_to_structure_guide(prop_schema)
            return result
        elif schema_type == "array":
            items = schema.get("items", {})
            return [self._schema_to_structure_guide(items)]
        elif schema_type == "string":
            if "enum" in schema:
                return schema["enum"][0]
            return "string"
        elif schema_type in ("integer", "number"):
            return 0
        elif schema_type == "boolean":
            return True
        elif schema_type == "null":
            return None
        else:
            return "value"
