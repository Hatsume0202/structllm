# StructLLM Project Completion Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Complete the StructLLM Python SDK project with examples, website, architecture diagrams, and updated documentation.

**Architecture:** StructLLM is a modular Python SDK with 6 core modules (schema, prompt, fixer, validator, llm_client, utils) plus an HTML/CSS/JS demo website and Graphviz architecture diagrams.

**Tech Stack:** Python 3.8+, jsonschema, pytest, pytest-cov, CodeMirror 6 (CDN), Graphviz, pyyaml (optional)

## Global Constraints

- Python 3.8+ compatibility
- Website must work by opening index.html directly (all dependencies via CDN)
- No additional Python dependencies beyond jsonschema (pyyaml is optional)
- All existing 60 tests must continue to pass
- Create meaningful code with proper docstrings and error handling

---

### Task 1: Create examples/prompt_generation.py

**Files:**
- Create: `examples/prompt_generation.py`

**Interfaces:**
- Consumes: `PromptGenerator` from `structllm.prompt`, `SchemaDefinition` from `structllm.schema`
- Produces: Runnable example script demonstrating prompt generation scenarios

- [ ] **Step 1: Write examples/prompt_generation.py**

Create a comprehensive example file showing:
1. Simple object schema prompt generation (JSON format)
2. Nested schema with arrays (nested objects within arrays)
3. YAML format output prompt
4. XML format output prompt
5. User prompt generation
6. Empty schema edge case
7. System prompt with task description
8. Few-shot examples with schema

```python
"""Examples of prompt generation with various schema configurations."""
import json
from structllm import PromptGenerator, SchemaDefinition


def main():
    generator = PromptGenerator()

    # 1. Simple object schema
    print("=== 1. Simple Object Schema (JSON format) ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "The person's name"},
            "age": {"type": "integer", "minimum": 0},
        },
        "required": ["name"],
    }
    prompt = generator.generate(schema, system_prompt="Extract person info from text.")
    print(prompt)
    print()

    # 2. Nested schema with arrays
    print("=== 2. Nested Schema with Arrays (JSON format) ===")
    schema_nested = {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "tags": {"type": "array", "items": {"type": "string"}},
            "metadata": {
                "type": "object",
                "properties": {
                    "author": {"type": "string"},
                    "version": {"type": "integer"},
                },
                "required": ["author"],
            },
        },
        "required": ["title", "metadata"],
    }
    prompt = generator.generate(schema_nested)
    print(prompt)
    print()

    # 3. YAML format
    print("=== 3. YAML Format ===")
    prompt = generator.generate(schema, output_format="yaml")
    print(prompt)
    print()

    # 4. XML format
    print("=== 4. XML Format ===")
    prompt = generator.generate(schema, output_format="xml")
    print(prompt)
    print()

    # 5. User prompt generation
    print("=== 5. User Prompt Generation ===")
    user_prompt = generator.generate_user_prompt(
        "My name is Alice and I am 30 years old.", schema
    )
    print(user_prompt)
    print()

    # 6. Empty schema
    print("=== 6. Empty Schema ===")
    empty_schema = {"type": "object", "properties": {}}
    prompt = generator.generate(empty_schema)
    print(prompt)
    print()

    # 7. Schema with constraints
    print("=== 7. Schema with Constraints ===")
    constrained_schema = {
        "type": "object",
        "properties": {
            "code": {"type": "string", "minLength": 2, "maxLength": 10, "pattern": "^[A-Z]+$"},
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "active": {"type": "boolean"},
        },
        "required": ["code", "score"],
    }
    prompt = generator.generate(constrained_schema, system_prompt="Validate test results.")
    print(prompt)
    print()

    # 8. Schema with enum
    print("=== 8. Schema with Enum ===")
    enum_schema = {
        "type": "object",
        "properties": {
            "status": {"type": "string", "enum": ["pending", "active", "inactive", "archived"]},
            "priority": {"type": "integer", "enum": [1, 2, 3]},
        },
        "required": ["status"],
    }
    prompt = generator.generate(enum_schema, examples=[
        {"input": "set status to pending with high priority", "output": {"status": "pending", "priority": 1}},
    ])
    print(prompt)
    print()

    print("=== Prompt Generation Examples Completed ===")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify both examples run correctly**

Run: `python3 examples/basic_usage.py` — should complete without errors
Run: `python3 examples/prompt_generation.py` — should complete without errors

- [ ] **Step 3: Commit**

```bash
git add examples/
git commit -m "Add prompt generation examples"
```

### Task 2: Create online demo website

**Files:**
- Create: `website/index.html`
- Create: `website/css/style.css`
- Create: `website/js/theme.js`
- Create: `website/js/schema-editor.js`
- Create: `website/js/prompt-generator.js`
- Create: `website/js/validator.js`
- Create: `website/js/app.js`

**Interfaces:**
- Consumes: CodeMirror 6 (CDN), localStorage for theme
- Produces: Standalone single-page app

- [ ] **Step 1: Create website directory and CSS**

Create `website/css/style.css` with:
- CSS custom properties for theme (light/dark)
- shadcn/ui-inspired design system
- Card layout, tabs, form controls
- Responsive breakpoints
- Smooth transitions

- [ ] **Step 2: Create theme.js**

Theme toggle with localStorage persistence, detecting system preference.

- [ ] **Step 3: Create schema-editor.js**

CodeMirror 6 integration for JSON schema editing with syntax validation.

- [ ] **Step 4: Create prompt-generator.js**

Prompt generation UI with format selection (JSON/YAML/XML), copy to clipboard.

- [ ] **Step 5: Create validator.js**

Schema validation and output fixing UI with error display.

- [ ] **Step 6: Create app.js**

Tab navigation, state management, main app orchestration.

- [ ] **Step 7: Create index.html**

Single-page application integrating all components, CDN-loaded resources.

- [ ] **Step 8: Verify website opens correctly**

Check: `website/index.html` exists and contains all required elements.

### Task 3: Create architecture diagram generator

**Files:**
- Create: `scripts/generate_diagrams.py`
- Create: `docs/images/` (directory)

**Interfaces:**
- Consumes: Graphviz Python bindings (`graphviz` package)
- Produces: PNG files in `docs/images/`

- [ ] **Step 1: Create scripts/generate_diagrams.py**

Generate two diagrams:
1. system_architecture.png — Module relationships and external dependencies
2. workflow.png — Data flow from Schema to structured output

- [ ] **Step 2: Install dependencies and run**

Run: `pip install graphviz && apt-get install -y graphviz fonts-noto-cjk && python3 scripts/generate_diagrams.py`

### Task 4: Update README.md

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: Current README.md content
- Produces: Complete documentation with all API references

- [ ] **Step 1: Expand README.md with full documentation**

Include:
- Feature overview
- Installation instructions
- Quick start example
- Full API reference
- Architecture description
- Online demo link placeholder
- Contributing guide

### Task 5: Run full test suite and verify

**Files:**
- Test: All existing test files pass

- [ ] **Step 1: Run full test suite**

Run: `python3 -m pytest tests/ -v --cov=structllm --cov-report=term-missing`

Expected: All 60+ tests pass.

- [ ] **Step 2: Fix any failures**

If any tests fail, fix source code until all pass.

### Task 6: Final verification

- [ ] **Step 1: Run all tests**
- [ ] **Step 2: Run both example scripts**
- [ ] **Step 3: Verify website file structure**
- [ ] **Step 4: Report final status**
