"""Examples of prompt generation with various schema configurations."""
from __future__ import annotations

import json
from structllm import PromptGenerator, SchemaDefinition


def simple_object_schema(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with a simple object schema (JSON format)."""
    print("=== 1. Simple Object Schema (JSON format) ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "The person's name"},
            "age": {"type": "integer", "minimum": 0},
        },
        "required": ["name"],
    }
    prompt = generator.generate(
        schema,
        system_prompt="Extract person info from text.",
    )
    print(prompt)
    print()


def nested_schema_with_arrays(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with nested objects and arrays."""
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


def yaml_format(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with YAML output format."""
    print("=== 3. YAML Format ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer", "minimum": 0},
        },
        "required": ["name"],
    }
    prompt = generator.generate(schema, output_format="yaml")
    print(prompt)
    print()


def xml_format(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with XML output format."""
    print("=== 4. XML Format ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer", "minimum": 0},
        },
        "required": ["name"],
    }
    prompt = generator.generate(schema, output_format="xml")
    print(prompt)
    print()


def user_prompt_generation(generator: PromptGenerator) -> None:
    """Demonstrate user prompt generation."""
    print("=== 5. User Prompt Generation ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer", "minimum": 0},
        },
        "required": ["name"],
    }
    user_prompt = generator.generate_user_prompt(
        "My name is Alice and I am 30 years old.",
        schema,
    )
    print(user_prompt)
    print()


def empty_schema(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with an empty schema."""
    print("=== 6. Empty Schema ===")
    empty_schema_def: dict = {"type": "object", "properties": {}}
    prompt = generator.generate(empty_schema_def)
    print(prompt)
    print()


def schema_with_constraints(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with various constraints."""
    print("=== 7. Schema with Constraints ===")
    constrained_schema = {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "minLength": 2,
                "maxLength": 10,
                "pattern": "^[A-Z]+$",
            },
            "score": {"type": "number", "minimum": 0, "maximum": 100},
            "active": {"type": "boolean"},
        },
        "required": ["code", "score"],
    }
    prompt = generator.generate(
        constrained_schema,
        system_prompt="Validate test results.",
    )
    print(prompt)
    print()


def schema_with_enum(generator: PromptGenerator) -> None:
    """Demonstrate prompt generation with enum values and examples."""
    print("=== 8. Schema with Enum ===")
    enum_schema = {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["pending", "active", "inactive", "archived"],
            },
            "priority": {"type": "integer", "enum": [1, 2, 3]},
        },
        "required": ["status"],
    }
    prompt = generator.generate(
        enum_schema,
        examples=[
            {
                "input": "set status to pending with high priority",
                "output": {"status": "pending", "priority": 1},
            },
        ],
    )
    print(prompt)
    print()


def schema_definition_export() -> None:
    """Demonstrate SchemaDefinition export capabilities."""
    print("=== 9. Schema Definition Export ===")
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "count": {"type": "integer"},
        },
        "required": ["name"],
    }
    sd = SchemaDefinition(schema)
    print("To dict:", sd.to_dict())
    print()
    print("To JSON:")
    print(sd.to_json())
    print()
    try:
        print("To YAML:")
        print(sd.to_yaml())
    except ImportError:
        print("PyYAML not installed, skipping YAML export.")
    print()


def main() -> None:
    """Run all prompt generation examples."""
    generator = PromptGenerator()

    demonstrations = [
        ("Simple Object Schema", lambda: simple_object_schema(generator)),
        ("Nested Schema with Arrays", lambda: nested_schema_with_arrays(generator)),
        ("YAML Format", lambda: yaml_format(generator)),
        ("XML Format", lambda: xml_format(generator)),
        ("User Prompt Generation", lambda: user_prompt_generation(generator)),
        ("Empty Schema", lambda: empty_schema(generator)),
        ("Schema with Constraints", lambda: schema_with_constraints(generator)),
        ("Schema with Enum", lambda: schema_with_enum(generator)),
        ("Schema Definition Export", schema_definition_export),
    ]

    for i, (title, demo) in enumerate(demonstrations, 1):
        print("=" * 60)
        print(f"Demo {i}: {title}")
        print("=" * 60)
        demo()

    print(f"\n{'=' * 60}")
    print("All prompt generation examples completed!")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
