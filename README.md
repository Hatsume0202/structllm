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
