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
