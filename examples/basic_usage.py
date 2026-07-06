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
