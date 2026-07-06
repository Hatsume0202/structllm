# StructLLM Full Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the complete StructLLM open-source tool — Python SDK for structured LLM output validation, prompt generation, output fixing, an interactive demo website, and architecture diagrams.

**Architecture:** The project has 3 independent subsystems: (1) a Python SDK with 7 modules, (2) a pure frontend demo website, (3) a diagram generation script. Tests and examples bridge between SDK modules.

**Tech Stack:** Python 3.8+, jsonschema, PyYAML (optional), pytest, pytest-cov, Graphviz (for diagrams), pure HTML/CSS/JS with CodeMirror CDN for website.

## Global Constraints

- All Python code must use type annotations
- Every public function/class must have a docstring
- Test coverage >= 80%
- Website must be openable directly from disk (no build step)
- All files listed in the spec must be created
- Architecture diagrams must use Noto Sans CJK SC font

---

### Task 1: Project Configuration Files

**Files:**
- Create: `/work/structllm/pyproject.toml`
- Create: `/work/structllm/.gitignore`
- Create: `/work/structllm/LICENSE`
- Create: `/work/structllm/README.md`

- [ ] **Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=64.0", "wheel"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "structllm"
version = "0.1.0"
description = "A Python SDK for structured LLM output validation, prompt generation, and output fixing"
readme = "README.md"
license = {text = "MIT"}
requires-python = ">=3.8"
dependencies = [
    "jsonschema>=4.0.0",
]
optional-dependencies = {
    yaml = ["pyyaml>=6.0"],
    dev = ["pytest>=7.0", "pytest-cov>=4.0"],
}

[tool.setuptools.packages.find]
include = ["structllm*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
```

- [ ] **Step 2: Create .gitignore**

```
__pycache__/
*.py[cod]
*$py.class
*.so
.env
dist/
build/
*.egg-info/
.eggs/
*.egg
.venv/
venv/
.DS_Store
*.log
.pytest_cache/
.coverage
htmlcov/
```

- [ ] **Step 3: Create LICENSE (MIT)**

```
MIT License

Copyright (c) 2026 StructLLM

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 4: Create README.md**

```markdown
# StructLLM

> Structure your LLM outputs — schema validation, prompt generation, and automatic output fixing.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)]()
[![Coverage](https://img.shields.io/badge/coverage-%3E80%25-brightgreen)]()

## Features

- **JSON Schema Validation** — Validate LLM outputs against JSON Schema with detailed error messages
- **Smart Prompt Generation** — Automatically generate prompts that guide LLMs to produce structured outputs
- **Auto-Fix Outputs** — Fix malformed JSON outputs with intelligent repair strategies
- **Multiple Formats** — Generate prompts for JSON, YAML, and XML output formats
- **Few-Shot Support** — Inject examples into prompts for better structured outputs
- **Python SDK** — Clean, typed Python API for integration into your projects
- **Online Demo** — Try it live in your browser with the interactive demo

## Quick Start

```bash
pip install structllm
```

```python
from structllm import SchemaValidator, PromptGenerator, OutputFixer

# Define your schema
schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer", "minimum": 0},
        "email": {"type": "string", "format": "email"}
    },
    "required": ["name", "email"]
}

# Generate a prompt for LLM
generator = PromptGenerator()
prompt = generator.generate(schema, "Extract user information from text")

# Validate LLM output
validator = SchemaValidator()
result = validator.validate({"name": "John", "age": 30, "email": "john@example.com"}, schema)
print(result.is_valid)  # True

# Fix malformed output
fixer = OutputFixer()
fixed = fixer.fix("{name: 'John', age: 30}", schema)
print(fixed.data)  # {"name": "John", "age": 30}
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     StructLLM SDK                        │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  Schema   │  │  Prompt  │  │  Output  │  │   LLM   │ │
│  │ Validator │  │Generator │  │  Fixer   │  │ Client  │ │
│  └─────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘ │
│        │              │             │              │      │
│  ┌─────┴──────────────┴─────────────┴──────────────┴──┐  │
│  │                    Utils                            │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────┐
│              Online Demo (HTML/CSS/JS)                   │
└─────────────────────────────────────────────────────────┘
```

## API Overview

### SchemaValidator
- `validate(data, schema)` → `ValidationResult`
- `validate_schema(schema)` → checks schema validity

### PromptGenerator
- `generate(schema, system_prompt=None, examples=None, format="json")` → prompt string
- `generate_user_prompt(user_input, schema)` → user prompt string

### OutputFixer
- `fix(raw_output, schema, max_retries=3, llm_client=None)` → fixed output

### LLMClient (Abstract)
- `OpenAIClient` — calls OpenAI API
- `MockLLMClient` — for testing

## Contributing

Contributions welcome! Please open an issue or PR.

## License

MIT
```

- [ ] **Step 5: Commit config files**

```bash
cd /work/structllm && git init && git add -A && git commit -m "chore: initial project scaffolding"
```

---

### Task 2: Python SDK — Schema Module

**Files:**
- Create: `/work/structllm/structllm/__init__.py`
- Create: `/work/structllm/structllm/schema.py`
- Create: `/work/structllm/tests/test_schema.py`

**Interfaces:**
- Consumes: jsonschema library
- Produces: `SchemaValidator.validate(data, schema) -> ValidationResult`, `SchemaValidator.validate_schema(schema) -> bool`, `SchemaDefinition` class

- [ ] **Step 1: Write schema.py with SchemaValidator and SchemaDefinition**

```python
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
```

- [ ] **Step 2: Write tests/test_schema.py**

```python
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
```

- [ ] **Step 3: Create __init__.py that exports everything**

```python
"""StructLLM - Structure your LLM outputs with schema validation, prompt generation, and output fixing."""

from structllm.schema import SchemaValidator, SchemaDefinition, ValidationResult
from structllm.prompt import PromptGenerator
from structllm.fixer import OutputFixer, JsonRepair
from structllm.utils import parse_json, format_validation_errors, deep_defaults, schema_to_type_hint
from structllm.validator import StructuredOutputValidator
from structllm.llm_client import LLMClient, OpenAIClient, MockLLMClient, LLMResult

__version__ = "0.1.0"
__all__ = [
    "SchemaValidator",
    "SchemaDefinition",
    "ValidationResult",
    "PromptGenerator",
    "OutputFixer",
    "JsonRepair",
    "LLMClient",
    "OpenAIClient",
    "MockLLMClient",
    "LLMResult",
    "StructuredOutputValidator",
    "parse_json",
    "format_validation_errors",
    "deep_defaults",
    "schema_to_type_hint",
]
```

- [ ] **Step 4: Run schema tests**

```bash
cd /work/structllm && python -m pytest tests/test_schema.py -v
```

- [ ] **Step 5: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add schema module with validator and definition classes"
```

---

### Task 3: Python SDK — Prompt Generator Module

**Files:**
- Create: `/work/structllm/structllm/prompt.py`
- Create: `/work/structllm/tests/test_prompt.py`

**Interfaces:**
- Consumes: nothing (uses schema dict directly)
- Produces: `PromptGenerator.generate(schema, system_prompt, examples, format) -> str`, `PromptGenerator.generate_user_prompt(user_input, schema) -> str`

- [ ] **Step 1: Write prompt.py**

```python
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
```

- [ ] **Step 2: Write tests/test_prompt.py**

```python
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
```

- [ ] **Step 3: Run prompt tests**

```bash
cd /work/structllm && python -m pytest tests/test_prompt.py -v
```

- [ ] **Step 4: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add prompt generator module"
```

---

### Task 4: Python SDK — Utils Module

**Files:**
- Create: `/work/structllm/structllm/utils.py`

**Interfaces:**
- Consumes: nothing
- Produces: `parse_json(text)`, `format_validation_errors(errors)`, `deep_defaults(schema)`, `schema_to_type_hint(schema)`

- [ ] **Step 1: Write utils.py**

```python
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
```

- [ ] **Step 2: Run util imports to verify**

```bash
cd /work/structllm && python -c "from structllm.utils import parse_json, format_validation_errors, deep_defaults, schema_to_type_hint; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add utils module with JSON parsing, error formatting, defaults, and type hints"
```

---

### Task 5: Python SDK — LLM Client Module

**Files:**
- Create: `/work/structllm/structllm/llm_client.py`

**Interfaces:**
- Consumes: nothing external (abstract base, mock implementation)
- Produces: `LLMClient` (abstract), `OpenAIClient`, `MockLLMClient`, `LLMResult`

- [ ] **Step 1: Write llm_client.py**

```python
"""LLM client abstractions for StructLLM."""
from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class LLMResult:
    """Result from an LLM generation call."""
    text: str
    structured_data: Optional[Any] = None
    usage: Optional[Dict[str, int]] = None
    model: Optional[str] = None


class LLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Generate text from an LLM.
        
        Args:
            prompt: The prompt to send to the LLM.
            schema: Optional JSON Schema for structured output.
            
        Returns:
            An LLMResult with the generated text and optional structured data.
        """
        ...


class MockLLMClient(LLMClient):
    """Mock LLM client for testing purposes.
    
    Returns predefined responses or generates structured mock data
    based on the provided schema.
    """
    
    def __init__(
        self,
        responses: Optional[List[str]] = None,
        default_response: str = '{"message": "mock response"}',
    ):
        """Initialize with optional predefined responses.
        
        Args:
            responses: A list of predefined responses to cycle through.
            default_response: Default response when responses list is exhausted.
        """
        self.responses = responses or []
        self._call_count = 0
        self.default_response = default_response

    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Return a mock response.
        
        Args:
            prompt: The prompt (ignored in mock).
            schema: Optional schema for generating structured mock data.
            
        Returns:
            An LLMResult with mock data.
        """
        if self._call_count < len(self.responses):
            text = self.responses[self._call_count]
        else:
            text = self.default_response
        self._call_count += 1

        structured_data = None
        if schema:
            try:
                data = json.loads(text)
                from structllm.schema import SchemaValidator
                validator = SchemaValidator()
                result = validator.validate(data, schema)
                if result.is_valid:
                    structured_data = data
            except json.JSONDecodeError:
                pass

        return LLMResult(
            text=text,
            structured_data=structured_data,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            model="mock-model",
        )

    @property
    def call_count(self) -> int:
        """Return the number of times generate has been called."""
        return self._call_count

    def add_response(self, response: str) -> None:
        """Add a response to the response list.
        
        Args:
            response: A response string to add.
        """
        self.responses.append(response)


class OpenAIClient(LLMClient):
    """LLM client that calls the OpenAI API.
    
    Requires the openai Python package: pip install openai
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o",
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
    ):
        """Initialize the OpenAI client.
        
        Args:
            api_key: OpenAI API key. If None, reads from OPENAI_API_KEY env var.
            model: Model name to use.
            temperature: Sampling temperature (lower = more deterministic).
            max_tokens: Maximum tokens in the response.
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None

    def _get_client(self):
        """Lazy-initialize the OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError:
                raise ImportError(
                    "The openai package is required to use OpenAIClient. "
                    "Install it with: pip install openai"
                )
            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Generate text using the OpenAI API.
        
        Args:
            prompt: The prompt to send.
            schema: Optional JSON Schema. If provided, uses response_format.
            
        Returns:
            An LLMResult with the generated content.
        """
        client = self._get_client()
        
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
        }
        
        if self.max_tokens is not None:
            kwargs["max_tokens"] = self.max_tokens

        if schema is not None:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "structured_output",
                    "schema": schema,
                    "strict": True,
                },
            }

        response = client.chat.completions.create(**kwargs)
        message = response.choices[0].message
        
        text = message.content or ""
        structured_data = None
        if schema and text:
            try:
                structured_data = json.loads(text)
            except json.JSONDecodeError:
                pass

        usage_dict = None
        if response.usage:
            usage_dict = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }

        return LLMResult(
            text=text,
            structured_data=structured_data,
            usage=usage_dict,
            model=self.model,
        )
```

- [ ] **Step 2: Run LLM client import verification**

```bash
cd /work/structllm && python -c "from structllm.llm_client import LLMClient, OpenAIClient, MockLLMClient, LLMResult; print('OK')"
cd /work/structllm && python -c "
from structllm.llm_client import MockLLMClient, LLMResult
client = MockLLMClient()
result = client.generate('test')
print(f'Text: {result.text}')
print(f'Call count: {client.call_count}')
"
```

- [ ] **Step 3: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add LLM client module with abstract, mock, and OpenAI implementations"
```

---

### Task 6: Python SDK — Fixer Module

**Files:**
- Create: `/work/structllm/structllm/fixer.py`
- Create: `/work/structllm/tests/test_fixer.py`

**Interfaces:**
- Consumes: SchemaValidator (from schema.py), parse_json (from utils.py), LLMClient (optional)
- Produces: `OutputFixer.fix(raw_output, schema, max_retries, llm_client) -> FixerResult`, `JsonRepair.repair_json(text) -> str`

- [ ] **Step 1: Write fixer.py**

```python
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
        text = re.sub(r'(?<=[{,]\s*)(\w[\w\d_]*(?=\s*:))', r'"\1"', text)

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
            if llm_client is not None and errors:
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
```

- [ ] **Step 2: Write tests/test_fixer.py**

```python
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
```

- [ ] **Step 3: Run fixer tests**

```bash
cd /work/structllm && python -m pytest tests/test_fixer.py -v
```

- [ ] **Step 4: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add output fixer module with JSON repair and type coercion"
```

---

### Task 7: Python SDK — Validator Module (StructuredOutputValidator)

**Files:**
- Create: `/work/structllm/structllm/validator.py`

**Interfaces:**
- Consumes: SchemaValidator, OutputFixer, LLMClient, parse_json
- Produces: `StructuredOutputValidator.validate_and_fix()`, `validate_output()`, `get_fix_suggestions()`

- [ ] **Step 1: Write validator.py**

```python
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
```

- [ ] **Step 2: Run validator import verification**

```bash
cd /work/structllm && python -c "from structllm.validator import StructuredOutputValidator, ValidatedOutput; print('OK')"
cd /work/structllm && python -c "
from structllm.validator import StructuredOutputValidator
v = StructuredOutputValidator()
# Test validation
result = v.validate_output('{\"name\": \"test\"}', {'type': 'object', 'properties': {'name': {'type': 'string'}}})
print(f'Valid: {result.is_valid}')
# Test suggestions
suggestions = v.get_fix_suggestions('{\"name\": 123}', {'type': 'object', 'properties': {'name': {'type': 'string'}}})
print(f'Suggestions: {suggestions}')
# Test validate_and_fix
vr = v.validate_and_fix('{\"name\": \"Alice\"}', {'type': 'object', 'properties': {'name': {'type': 'string'}, 'email': {'type': 'string'}}, 'required': ['name', 'email']})
print(f'Fixed: {vr.is_valid}, Data: {vr.data}')
"
```

- [ ] **Step 3: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add structured output validator with integrated pipeline"
```

---

### Task 8: Examples

**Files:**
- Create: `/work/structllm/examples/basic_usage.py`
- Create: `/work/structllm/examples/prompt_generation.py`

- [ ] **Step 1: Write basic_usage.py**

```python
"""Complete usage example of the StructLLM SDK."""
import json
from structllm import (
    SchemaValidator,
    SchemaDefinition,
    PromptGenerator,
    OutputFixer,
    StructuredOutputValidator,
    MockLLMClient,
    parse_json,
    format_validation_errors,
)

def main():
    # Define a schema for user profile extraction
    schema = {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "The user's full name",
            },
            "age": {
                "type": "integer",
                "minimum": 0,
                "maximum": 150,
                "description": "The user's age in years",
            },
            "email": {
                "type": "string",
                "format": "email",
                "description": "The user's email address",
            },
            "interests": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of user interests",
            },
            "is_active": {
                "type": "boolean",
                "description": "Whether the user is active",
            },
        },
        "required": ["name", "email"],
    }

    print("=" * 60)
    print("StructLLM SDK - Basic Usage Example")
    print("=" * 60)

    # 1. Validate schema
    print("\n1. Validating Schema...")
    validator = SchemaValidator()
    schema_result = validator.validate_schema(schema)
    print(f"   Schema valid: {schema_result.is_valid}")

    # 2. Generate prompt
    print("\n2. Generating Prompt...")
    generator = PromptGenerator()
    examples = [
        {
            "input": "Hi I'm John Doe, 28, john@example.com, likes coding and hiking",
            "output": {
                "name": "John Doe",
                "age": 28,
                "email": "john@example.com",
                "interests": ["coding", "hiking"],
                "is_active": True,
            },
        }
    ]
    prompt = generator.generate(
        schema,
        system_prompt="Extract user profile information from the given text.",
        examples=examples,
    )
    print(f"   Generated prompt ({len(prompt)} chars):")
    print("-" * 40)
    print(prompt[:500] + "...")
    print("-" * 40)

    # 3. Simulate LLM output (malformed)
    print("\n3. Simulating LLM Output (with errors)...")
    malformed_output = """{
        name: "Jane Smith",
        'age': "29",
        email: jane@example.com,
        interests: ["reading", "traveling",],
        is_active: True,
    }"""
    print(f"   Raw output: {malformed_output}")

    # 4. Parse JSON (with repair)
    print("\n4. Parsing JSON...")
    parsed = parse_json(malformed_output)
    print(f"   Parsed successfully: {parsed is not None}")

    # 5. Fix output
    print("\n5. Fixing Output...")
    fixer = OutputFixer()
    fix_result = fixer.fix(malformed_output, schema)
    print(f"   Success: {fix_result.success}")
    print(f"   Attempts: {fix_result.attempts}")
    print(f"   Fixed data: {json.dumps(fix_result.data, indent=2)}")

    # 6. One-stop validate and fix
    print("\n6. One-Stop Validate & Fix...")
    ssv = StructuredOutputValidator()
    result = ssv.validate_and_fix(malformed_output, schema)
    print(f"   Is valid: {result.is_valid}")
    print(f"   Was fixed: {result.was_fixed}")
    print(f"   Data: {json.dumps(result.data, indent=2)}")

    # 7. Get fix suggestions
    print("\n7. Fix Suggestions...")
    suggestions = ssv.get_fix_suggestions(malformed_output, schema)
    for s in suggestions:
        print(f"   - {s}")

    # 8. SchemaDefinition export
    print("\n8. Schema Definition Export...")
    sd = SchemaDefinition(schema)
    print(f"   JSON:\n{sd.to_json()}")
    try:
        print(f"   YAML:\n{sd.to_yaml()}")
    except ImportError:
        print("   YAML export: PyYAML not installed, skipping")

    # 9. Mock LLM Client
    print("\n9. Mock LLM Client...")
    mock_llm = MockLLMClient(responses=[
        '{"name": "Mock User", "email": "mock@test.com", "age": 25, "interests": ["mock"], "is_active": true}',
    ])
    llm_result = mock_llm.generate("extract profile", schema=schema)
    print(f"   Text: {llm_result.text}")
    print(f"   Structured data: {llm_result.structured_data}")
    print(f"   Call count: {mock_llm.call_count}")

    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Write prompt_generation.py**

```python
"""Examples of various prompt generation scenarios."""
from structllm import PromptGenerator


def main():
    generator = PromptGenerator()

    # Example 1: Simple object schema
    print("=" * 60)
    print("Example 1: Simple Object Schema")
    print("=" * 60)
    person_schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Person's full name"},
            "age": {"type": "integer", "minimum": 0, "maximum": 150},
            "email": {"type": "string", "format": "email"},
        },
        "required": ["name", "email"],
    }
    prompt = generator.generate(
        person_schema,
        system_prompt="Extract personal information from the user's message.",
        output_format="json",
    )
    print(prompt[:600])
    print("..." + "\n")

    # Example 2: Nested schema with arrays
    print("=" * 60)
    print("Example 2: Nested Schema with Arrays")
    print("=" * 60)
    product_schema = {
        "type": "object",
        "properties": {
            "product_name": {"type": "string", "description": "Product name"},
            "price": {"type": "number", "minimum": 0},
            "tags": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Product tags",
            },
            "reviews": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "user": {"type": "string"},
                        "rating": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5,
                        },
                        "comment": {"type": "string"},
                    },
                    "required": ["user", "rating"],
                },
            },
        },
        "required": ["product_name", "price"],
    }
    prompt = generator.generate(
        product_schema,
        system_prompt="Extract product information from the product description.",
        examples=[
            {
                "input": "Apple iPhone 15, $999, electronics, phone, 5 stars by John",
                "output": {
                    "product_name": "iPhone 15",
                    "price": 999.0,
                    "tags": ["electronics", "phone"],
                    "reviews": [{"user": "John", "rating": 5}],
                },
            }
        ],
        output_format="json",
    )
    print(prompt[:600])
    print("..." + "\n")

    # Example 3: YAML format
    print("=" * 60)
    print("Example 3: YAML Output Format")
    print("=" * 60)
    config_schema = {
        "type": "object",
        "properties": {
            "host": {"type": "string"},
            "port": {"type": "integer", "minimum": 1, "maximum": 65535},
            "debug": {"type": "boolean"},
        },
        "required": ["host", "port"],
    }
    prompt = generator.generate(
        config_schema,
        system_prompt="Convert the user's server configuration request to YAML.",
        output_format="yaml",
    )
    print(prompt[:600])
    print("..." + "\n")

    # Example 4: XML format
    print("=" * 60)
    print("Example 4: XML Output Format")
    print("=" * 60)
    prompt = generator.generate(
        person_schema,
        system_prompt="Extract personal information.",
        output_format="xml",
    )
    print(prompt[:600])
    print("..." + "\n")

    # Example 5: User prompt generation
    print("=" * 60)
    print("Example 5: User Prompt Generation")
    print("=" * 60)
    user_prompt = generator.generate_user_prompt(
        "My name is Bob and I'm 35 years old. My email is bob@example.com.",
        person_schema,
    )
    print(user_prompt)
    print()

    # Example 6: Empty schema
    print("=" * 60)
    print("Example 6: Empty Schema")
    print("=" * 60)
    prompt = generator.generate(
        {"type": "object", "properties": {}},
        system_prompt="Extract any information.",
    )
    print(prompt[:400])
    print("..." + "\n")

    print("All prompt generation examples completed!")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Run examples**

```bash
cd /work/structllm && python examples/basic_usage.py
cd /work/structllm && python examples/prompt_generation.py
```

- [ ] **Step 4: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add usage examples"
```

---

### Task 9: Run All Tests and Verify Coverage

- [ ] **Step 1: Run all tests**

```bash
cd /work/structllm && python -m pytest tests/ -v --cov=structllm --cov-report=term-missing
```

- [ ] **Step 2: Ensure coverage >= 80%, fix if needed**

```bash
cd /work/structllm && python -m pytest tests/ -v --cov=structllm --cov-report=term-missing --cov-fail-under=80
```

- [ ] **Step 3: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "test: all tests passing with >=80% coverage"
```

---

### Task 10: Website — HTML

**Files:**
- Create: `/work/structllm/website/index.html`

- [ ] **Step 1: Write website/index.html**

The website is a single-page app with:
- Schema editor (CodeMirror 6 via CDN)
- Prompt generator
- Output validator
- Output fixer
- Interactive workflow
- Dark/light theme toggle
- Modern responsive design

The HTML structure includes:
- Navigation with sections
- Schema editor tab with CodeMirror
- Prompt generator tab
- Validator & fixer tab
- Interactive demo tab
- Theme toggle

- [ ] **Step 2: Write website/css/style.css**

Modern styling with:
- CSS variables for theming (light/dark)
- shadcn/ui-inspired design
- Responsive layout
- Smooth transitions
- Card-based component design
- Custom scrollbar styling

- [ ] **Step 3: Write website/js/theme.js**

Theme management:
- Local storage persistence
- System preference detection
- Toggle button
- CSS variable switching

- [ ] **Step 4: Write website/js/schema-editor.js**

Schema editor component:
- CodeMirror 6 integration
- Schema validation feedback
- Error highlighting
- Format JSON button

- [ ] **Step 5: Write website/js/prompt-generator.js**

Prompt generator component:
- Generate prompts from schema
- Copy to clipboard
- Format selection (JSON/YAML/XML)
- System prompt input
- Examples management

- [ ] **Step 6: Write website/js/validator.js**

Validator and fixer component:
- Paste LLM output
- Validate against schema
- Display detailed errors
- Auto-fix output
- Show fixed result

- [ ] **Step 7: Write website/js/app.js**

Main application:
- Tab navigation/routing
- State management
- Event handling
- Integration between components

- [ ] **Step 8: Verify website works**

```bash
cd /work/structllm && python -m http.server 8000 --directory website &
# In browser, open http://localhost:8000
```

- [ ] **Step 9: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "feat: add interactive demo website"
```

---

### Task 11: Architecture Diagram Generation Script

**Files:**
- Create: `/work/structllm/scripts/generate_diagrams.py`

- [ ] **Step 1: Write scripts/generate_diagrams.py**

```python
"""Generate architecture and workflow diagrams for StructLLM using Graphviz."""
import os
import subprocess
import sys


def check_fonts():
    """Ensure CJK fonts are installed for Chinese text rendering."""
    result = subprocess.run(
        ["fc-list", ":lang=zh"],
        capture_output=True, text=True
    )
    if "Noto" not in result.stdout:
        print("Installing Noto CJK fonts...")
        subprocess.run(
            ["apt-get", "install", "-y", "fonts-noto-cjk"],
            check=True
        )
    else:
        print("CJK fonts already installed.")


def generate_architecture_diagram(output_dir):
    """Generate system architecture diagram."""
    from graphviz import Digraph
    
    dot = Digraph(
        name="structllm_architecture",
        format="png",
        graph_attr={
            "rankdir": "TB",
            "label": "StructLLM 系统架构图",
            "labelloc": "t",
            "fontsize": "24",
            "fontname": "Noto Sans CJK SC",
            "bgcolor": "#ffffff",
            "pad": "0.5",
            "dpi": "150",
        },
        node_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "11",
        },
        edge_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "9",
        },
    )
    
    # SDK Layer
    with dot.subgraph(name="cluster_sdk") as sdk:
        sdk.attr(
            label="StructLLM SDK",
            style="filled",
            fillcolor="#e3f2fd",
            color="#1565c0",
            fontname="Noto Sans CJK SC",
            fontsize="14",
        )
        sdk.node("schema", "Schema Module\n验证器 / 定义", shape="box", style="filled", fillcolor="#bbdefb")
        sdk.node("prompt", "Prompt Module\n提示词生成器", shape="box", style="filled", fillcolor="#bbdefb")
        sdk.node("fixer", "Fixer Module\n输出修复器", shape="box", style="filled", fillcolor="#bbdefb")
        sdk.node("validator", "Validator Module\n集成验证管道", shape="box", style="filled", fillcolor="#bbdefb")
        sdk.node("llm_client", "LLM Client\n抽象客户端", shape="box", style="filled", fillcolor="#bbdefb")
        sdk.node("utils", "Utils Module\n工具函数", shape="box", style="filled", fillcolor="#bbdefb")

    # External Layer
    with dot.subgraph(name="cluster_external") as ext:
        ext.attr(
            label="外部系统",
            style="filled",
            fillcolor="#fff3e0",
            color="#e65100",
            fontname="Noto Sans CJK SC",
            fontsize="14",
        )
        ext.node("user", "用户 / 开发者", shape="ellipse", style="filled", fillcolor="#ffe0b2")
        ext.node("llm", "LLM API\n(OpenAI / 其他)", shape="ellipse", style="filled", fillcolor="#ffe0b2")
        ext.node("schema_file", "Schema 文件\n(JSON / YAML)", shape="folder", style="filled", fillcolor="#ffe0b2")

    # Demo Layer
    with dot.subgraph(name="cluster_demo") as demo:
        demo.attr(
            label="在线 Demo",
            style="filled",
            fillcolor="#e8f5e9",
            color="#2e7d32",
            fontname="Noto Sans CJK SC",
            fontsize="14",
        )
        demo.node("web", "Web 界面\n(HTML/CSS/JS)", shape="box3d", style="filled", fillcolor="#c8e6c9", fontname="Noto Sans CJK SC")

    # Relationships
    dot.edge("schema_file", "schema", label="加载")
    dot.edge("schema", "prompt", label="生成提示词")
    dot.edge("prompt", "user", label="提供提示词")
    dot.edge("user", "llm", label="调用 API")
    dot.edge("llm", "fixer", label="原始输出")
    dot.edge("fixer", "validator", label="修复后")
    dot.edge("validator", "user", label="结构化数据")
    dot.edge("utils", "fixer", label="解析/默认值")
    dot.edge("llm_client", "fixer", label="重试修复")
    dot.edge("schema", "validator", label="验证")
    dot.edge("web", "schema", label="编辑 Schema")
    dot.edge("web", "fixer", label="修复输出")

    output_path = os.path.join(output_dir, "architecture")
    dot.render(output_path, cleanup=True)
    print(f"Architecture diagram saved to {output_path}.png")


def generate_workflow_diagram(output_dir):
    """Generate workflow/data-flow diagram."""
    from graphviz import Digraph
    
    dot = Digraph(
        name="structllm_workflow",
        format="png",
        graph_attr={
            "rankdir": "LR",
            "label": "StructLLM 工作流程图",
            "labelloc": "t",
            "fontsize": "24",
            "fontname": "Noto Sans CJK SC",
            "bgcolor": "#ffffff",
            "pad": "0.5",
            "dpi": "150",
        },
        node_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "11",
            "shape": "box",
            "style": "filled",
        },
        edge_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "9",
        },
    )

    # Define nodes with colors
    dot.node("start", "开始\n定义 Schema", fillcolor="#c8e6c9")
    dot.node("validate_schema", "验证 Schema\n是否合法", fillcolor="#bbdefb")
    dot.node("generate_prompt", "生成提示词\n包含 Schema/示例", fillcolor="#bbdefb")
    dot.node("call_llm", "调用 LLM\n获取原始输出", fillcolor="#fff9c4")
    dot.node("parse_output", "解析输出\n尝试 JSON 解析", fillcolor="#ffe0b2")
    dot.node("valid_json", "JSON 合法?", shape="diamond", fillcolor="#fff9c4")
    dot.node("repair_json", "修复 JSON\n语法错误修复", fillcolor="#ffccbc")
    dot.node("validate_schema_match", "验证 Schema\n字段/类型检查", fillcolor="#bbdefb")
    dot.node("schema_valid", "符合 Schema?", shape="diamond", fillcolor="#fff9c4")
    dot.node("fill_defaults", "填充默认值\n缺失字段补全", fillcolor="#ffccbc")
    dot.node("coerce_types", "类型转换\n字符串→数字等", fillcolor="#ffccbc")
    dot.node("retry_llm", "LLM 重试\n重新生成输出", fillcolor="#ffe0b2")
    dot.node("success", "成功\n结构化数据输出", shape="ellipse", fillcolor="#c8e6c9")
    dot.node("fail", "失败\n返回错误信息", shape="ellipse", fillcolor="#ffcdd2")

    # Retry counter
    dot.node("retry_check", "重试次数\n< 最大?", shape="diamond", fillcolor="#fff9c4")

    # Edges
    dot.edge("start", "validate_schema")
    dot.edge("validate_schema", "generate_prompt", label="合法")
    dot.edge("validate_schema", "fail", label="不合法")
    dot.edge("generate_prompt", "call_llm")
    dot.edge("call_llm", "parse_output")
    dot.edge("parse_output", "valid_json")
    dot.edge("valid_json", "repair_json", label="否")
    dot.edge("valid_json", "validate_schema_match", label="是")
    dot.edge("repair_json", "valid_json", label="修复后重试")
    dot.edge("validate_schema_match", "schema_valid", label="验证")
    dot.edge("schema_valid", "success", label="是")
    dot.edge("schema_valid", "fill_defaults", label="否")
    dot.edge("fill_defaults", "coerce_types")
    dot.edge("coerce_types", "retry_check")
    dot.edge("retry_check", "retry_llm", label="是")
    dot.edge("retry_check", "fail", label="否")
    dot.edge("retry_llm", "parse_output", label="重试")

    output_path = os.path.join(output_dir, "workflow")
    dot.render(output_path, cleanup=True)
    print(f"Workflow diagram saved to {output_path}.png")


def main():
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "images")
    os.makedirs(output_dir, exist_ok=True)
    
    check_fonts()
    generate_architecture_diagram(output_dir)
    generate_workflow_diagram(output_dir)
    print("All diagrams generated successfully!")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run diagram generation**

```bash
cd /work/structllm && python scripts/generate_diagrams.py
```

- [ ] **Step 3: Verify diagrams exist**

```bash
ls -la /work/structllm/docs/images/
```

- [ ] **Step 4: Commit**

```bash
cd /work/structllm && git add -A && git commit -m "docs: add architecture and workflow diagrams"
```

---

### Task 12: Final Verification

- [ ] **Step 1: Run complete test suite**

```bash
cd /work/structllm && python -m pytest tests/ -v --cov=structllm --cov-report=term-missing --cov-fail-under=80
```

- [ ] **Step 2: Run all examples**

```bash
cd /work/structllm && python examples/basic_usage.py
cd /work/structllm && python examples/prompt_generation.py
```

- [ ] **Step 3: Verify all files exist**

```bash
cd /work/structllm && echo "Files:" && find . -type f | sort
```

- [ ] **Step 4: Final commit**

```bash
cd /work/structllm && git add -A && git commit -m "chore: final verification and cleanup"
```
