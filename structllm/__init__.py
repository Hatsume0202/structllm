"""StructLLM - Structure your LLM outputs with schema validation, prompt generation, and output fixing."""

from structllm.schema import SchemaValidator, SchemaDefinition, ValidationResult

__version__ = "0.1.0"
__all__ = [
    "SchemaValidator",
    "SchemaDefinition",
    "ValidationResult",
]
