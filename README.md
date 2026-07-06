# StructLLM

> **Structure your LLM outputs** — Schema validation, prompt generation, automatic output fixing, and more.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)]()
[![Coverage](https://img.shields.io/badge/coverage-%3E80%25-brightgreen)]()

---

## Features

- **✅ JSON Schema Validation** — Validate LLM outputs against JSON Schema with detailed, human-readable error messages
- **📝 Smart Prompt Generation** — Automatically generate system prompts that guide LLMs to produce structured outputs in JSON, YAML, or XML
- **🔧 Auto-Fix Outputs** — Fix malformed JSON outputs with intelligent multi-strategy repair (syntax repair, type coercion, missing field filling, optional LLM-based fixing)
- **📦 Schema Definition Management** — Load, validate, and export schemas from/to JSON, YAML, and Python dictionaries
- **🎯 Few-Shot Support** — Inject input/output examples into prompts for better structured output quality
- **🤖 LLM Client Abstractions** — Built-in OpenAI client, mock client for testing, and abstract base class for custom integrations
- **🔄 One-Stop Pipeline** — Validate, fix, and suggest improvements in a single call with `StructuredOutputValidator`
- **🌐 Online Demo** — Try it live in your browser (see [Online Demo](#-online-demo))

---

## Installation

```bash
pip install structllm
```

### Optional Dependencies

```bash
# YAML support (schema export/import)
pip install structllm[yaml]

# OpenAI integration
pip install openai

# Development
pip install structllm[dev]
```

### From Source

```bash
git clone https://github.com/structllm/structllm.git
cd structllm
pip install -e .
```

---

## Quick Start

```python
from structllm import SchemaValidator, PromptGenerator, OutputFixer

# Define your schema
schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer", "minimum": 0},
        "email": {"type": "string", "format": "email"},
    },
    "required": ["name", "email"],
}

# 1. Generate a prompt that guides the LLM
generator = PromptGenerator()
prompt = generator.generate(
    schema,
    system_prompt="Extract user information from the given text.",
    output_format="json",
)
print(prompt)

# 2. Validate LLM output
validator = SchemaValidator()
result = validator.validate(
    {"name": "John", "age": 30, "email": "john@example.com"},
    schema,
)
print(f"Valid: {result.is_valid}")  # True

# 3. Fix malformed output automatically
fixer = OutputFixer()
malformed = "{name: 'John', age: 30}"  # Missing quotes, missing email
fixed = fixer.fix(malformed, schema)
print(f"Fixed: {fixed.success}")  # True
print(fixed.data)  # {"name": "John", "age": 30, "email": ""}
```

---

## API Overview

### SchemaValidator

Validates Python data against JSON Schema definitions using the `jsonschema` library.

```python
from structllm import SchemaValidator

validator = SchemaValidator()

# Validate data against a schema
result = validator.validate(data, schema)
result.is_valid      # bool
result.errors        # list of ValidationError objects
result.error_messages  # list of error message strings

# Validate the schema itself
schema_result = validator.validate_schema(schema)
```

### SchemaDefinition

Load, manage, and export JSON Schema definitions.

```python
from structllm import SchemaDefinition

# From dictionary
sd = SchemaDefinition.from_dict({"type": "object", "properties": {...}})

# From JSON string
sd = SchemaDefinition.from_json('{"type": "object", ...}')

# From JSON file
sd = SchemaDefinition.from_json_file("path/to/schema.json")

# From YAML file (requires pyyaml)
sd = SchemaDefinition.from_yaml_file("path/to/schema.yaml")

# Export
sd.to_dict()         # → dict
sd.to_json()         # → formatted JSON string
sd.to_yaml()         # → YAML string (requires pyyaml)
```

### PromptGenerator

Generates prompts that guide LLMs to produce structured output.

```python
from structllm import PromptGenerator

generator = PromptGenerator()

# Generate system prompt
prompt = generator.generate(
    schema,
    system_prompt="Extract user information from text.",
    examples=[
        {
            "input": "John is 28 years old",
            "output": {"name": "John", "age": 28},
        },
    ],
    output_format="json",  # "json", "yaml", or "xml"
)

# Generate user prompt
user_prompt = generator.generate_user_prompt(
    "My name is Alice and I am 30 years old.",
    schema,
)
```

### OutputFixer

Automatically fixes malformed LLM outputs to match a schema using multiple strategies.

Fix strategies (applied in order):
1. **Direct JSON parsing** — Try parsing as-is
2. **JSON repair** — Fix syntax errors (single quotes, trailing commas, unquoted keys, etc.)
3. **Fill missing fields** — Add default values for missing required/optional fields
4. **Type coercion** — Convert between types (string→int, string→bool, etc.)
5. **LLM-based fixing** — If an `llm_client` is provided, ask the LLM to fix the output

```python
from structllm import OutputFixer

fixer = OutputFixer()
result = fixer.fix(
    raw_output="{name: 'John', age: '30'}",
    schema=schema,
    max_retries=3,
    llm_client=None,  # Optional: pass an LLMClient for AI-powered fixing
)
result.success   # bool
result.data      # Fixed data (dict or None)
result.attempts  # Number of fix attempts
result.errors    # List of error messages
```

#### JsonRepair Utility

```python
from structllm import JsonRepair

# Repair JSON syntax
repaired = JsonRepair.repair_json("{name: 'John',}")
# → '{"name": "John"}'

# Try to parse with auto-repair
parsed = JsonRepair.try_parse_json(text)
```

### StructuredOutputValidator

One-stop pipeline for validate → fix → suggest.

```python
from structllm import StructuredOutputValidator

ssv = StructuredOutputValidator()

# Validate and auto-fix
result = ssv.validate_and_fix(output, schema)
result.is_valid          # bool
result.data              # Validated/fixed data
result.was_fixed         # Whether fixing was applied

# Quick validation
validation = ssv.validate_output(output, schema)

# Get fix suggestions
suggestions = ssv.get_fix_suggestions(output, schema)
```

### LLM Clients

```python
from structllm import MockLLMClient, OpenAIClient

# Mock client for testing
mock = MockLLMClient(responses=[
    '{"name": "Alice", "age": 30}',
])
result = mock.generate("extract info", schema=schema)
print(result.structured_data)  # {"name": "Alice", "age": 30}

# OpenAI client (requires openai package)
client = OpenAIClient(
    api_key="sk-...",  # Or set OPENAI_API_KEY env var
    model="gpt-4o",
    temperature=0.1,
)
result = client.generate("extract info", schema=schema)
```

### Utility Functions

```python
from structllm import parse_json, format_validation_errors, deep_defaults, schema_to_type_hint

# Parse JSON from text (tries multiple strategies)
data = parse_json("```json\n{\"name\": \"test\"}\n```")

# Format validation errors as readable string
print(format_validation_errors(errors))

# Generate default values from schema
defaults = deep_defaults(schema)

# Convert schema to Python type hint
hint = schema_to_type_hint(schema)
```

---

## Examples

See the [examples/](examples/) directory for runnable scripts:

- **basic_usage.py** — Complete SDK walkthrough (schema, prompt, fix, validate, mock LLM)
- **prompt_generation.py** — Various prompt generation scenarios (nested schemas, YAML/XML formats, enums, constraints)

Run them:
```bash
cd structllm
python3 -m examples.basic_usage
python3 -m examples.prompt_generation
```

---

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

### Data Flow

```
Schema → PromptGenerator → LLM → Raw Output
                                   ↓
                            OutputFixer / StructuredOutputValidator
                                   ↓
                            Validated Structured Data
```

---

## 📊 Architecture Diagrams

System architecture and workflow diagrams are available in [docs/images/](docs/images/):

- **system_architecture.png** — Module relationships and external dependencies
- **workflow.png** — Data flow from schema definition to structured output

Generate them with:
```bash
pip install graphviz   # Requires system graphviz: apt-get install graphviz
python3 scripts/generate_diagrams.py
```

---

## 🌐 Online Demo

Try StructLLM in your browser at the [online demo](website/index.html) — no installation required.

Open `website/index.html` directly in your browser (all dependencies loaded via CDN).

Features:
- **Schema Editor** — Edit and validate JSON schemas with CodeMirror 6
- **Prompt Generator** — Generate prompts in JSON/YAML/XML formats
- **Output Validator** — Validate LLM outputs against schemas
- **Output Fixer** — Auto-fix malformed JSON outputs
- **Interactive Workflow** — End-to-end pipeline demo

---

## Development

### Setup

```bash
git clone https://github.com/structllm/structllm.git
cd structllm
pip install -e ".[dev]"
```

### Running Tests

```bash
python3 -m pytest tests/ -v --cov=structllm --cov-report=term-missing
```

### Project Structure

```
structllm/
├── structllm/              # Core Python SDK
│   ├── __init__.py         # Public API exports
│   ├── schema.py           # SchemaValidator, SchemaDefinition
│   ├── prompt.py           # PromptGenerator
│   ├── fixer.py            # OutputFixer, JsonRepair
│   ├── validator.py        # StructuredOutputValidator
│   ├── llm_client.py       # LLMClient, OpenAIClient, MockLLMClient
│   └── utils.py            # parse_json, deep_defaults, etc.
├── tests/                  # Test suite
│   ├── test_schema.py
│   ├── test_prompt.py
│   └── test_fixer.py
├── examples/               # Usage examples
│   ├── basic_usage.py
│   └── prompt_generation.py
├── website/                # Online demo (standalone HTML/JS/CSS)
│   ├── index.html
│   ├── css/style.css
│   └── js/
├── scripts/                # Utility scripts
│   └── generate_diagrams.py
├── docs/
│   └── images/             # Generated diagrams
├── README.md
└── pyproject.toml
```

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Open an issue to discuss your proposed changes
2. Fork the repository
3. Create a feature branch
4. Write tests for your changes
5. Submit a pull request

### Guidelines

- Maintain Python 3.8+ compatibility
- Follow existing code style and naming conventions
- Add tests for new functionality
- Ensure all tests pass before submitting

---

## License

MIT License. See [LICENSE](LICENSE) for details.
