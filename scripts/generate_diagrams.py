"""Generate architecture and workflow diagrams for StructLLM using Graphviz."""
import os
import sys

try:
    from graphviz import Digraph
except ImportError:
    print("graphviz package not installed. Run: pip install graphviz")
    sys.exit(1)


DIAGRAMS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "images")


def create_system_architecture():
    """Generate system architecture diagram showing StructLLM modules and external systems."""
    dot = Digraph(
        name="structllm_architecture",
        comment="StructLLM System Architecture",
        format="png",
        graph_attr={
            "rankdir": "TB",
            "fontname": "Noto Sans CJK SC",
            "fontsize": "16",
            "label": "StructLLM System Architecture",
            "labelloc": "t",
            "dpi": "150",
            "bgcolor": "#ffffff",
            "pad": "0.5",
            "splines": "ortho",
        },
        node_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "11",
            "shape": "box",
            "style": "filled,rounded",
            "penwidth": "1.5",
        },
        edge_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "9",
        },
    )

    # External systems
    dot.node("user", "User / Application", fillcolor="#dbeafe", color="#3b82f6")
    dot.node("llm", "LLM (OpenAI, etc.)", fillcolor="#fef3c7", color="#f59e0b")

    # Core SDK modules
    with dot.subgraph(name="cluster_sdk") as sdk:
        sdk.attr(
            label="StructLLM SDK",
            style="filled,rounded",
            fillcolor="#f8fafc",
            color="#94a3b8",
            fontsize="14",
        )
        sdk.node("schema", "SchemaValidator\nSchemaDefinition", fillcolor="#e0e7ff", color="#6366f1")
        sdk.node("prompt", "PromptGenerator", fillcolor="#d1fae5", color="#10b981")
        sdk.node("fixer", "OutputFixer\nJsonRepair", fillcolor="#fce7f3", color="#ec4899")
        sdk.node("validator", "StructuredOutput\nValidator", fillcolor="#e0e7ff", color="#6366f1")
        sdk.node("client", "LLMClient\nMockLLMClient\nOpenAIClient", fillcolor="#fef3c7", color="#f59e0b")
        sdk.node("utils", "Utils\n(parse_json,\nformat_errors,\ndeep_defaults,\nschema_to_type_hint)", fillcolor="#f3e8ff", color="#a855f7")

    # Data flow edges
    dot.edge("user", "schema", label="Define Schema", arrowhead="vee")
    dot.edge("user", "prompt", label="Generate Prompt", arrowhead="vee")
    dot.edge("user", "validator", label="Validate/Fix", arrowhead="vee")
    dot.edge("user", "fixer", label="Fix Output", arrowhead="vee")

    dot.edge("schema", "validator", label="Validate", arrowhead="vee")
    dot.edge("schema", "prompt", label="Schema def", arrowhead="vee", style="dashed")
    dot.edge("schema", "fixer", label="Schema def", arrowhead="vee", style="dashed")
    dot.edge("prompt", "llm", label="Send prompt", arrowhead="vee")
    dot.edge("llm", "fixer", label="Raw output", arrowhead="vee")
    dot.edge("fixer", "validator", label="Fixed data", arrowhead="vee", style="dashed")
    dot.edge("client", "llm", label="API call", arrowhead="vee", style="dashed")

    # Utils dependence
    dot.edge("utils", "fixer", label="Used by", arrowhead="vee", style="dotted", color="#a855f7")
    dot.edge("utils", "validator", label="Used by", arrowhead="vee", style="dotted", color="#a855f7")

    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    output_path = os.path.join(DIAGRAMS_DIR, "system_architecture")
    dot.render(output_path, cleanup=True)
    print(f"System architecture diagram saved to: {output_path}.png")


def create_workflow():
    """Generate workflow diagram showing the data flow from schema to structured output."""
    dot = Digraph(
        name="structllm_workflow",
        comment="StructLLM Workflow",
        format="png",
        graph_attr={
            "rankdir": "LR",
            "fontname": "Noto Sans CJK SC",
            "fontsize": "16",
            "label": "StructLLM Workflow: From Schema to Structured Output",
            "labelloc": "t",
            "dpi": "150",
            "bgcolor": "#ffffff",
            "pad": "0.5",
            "splines": "ortho",
        },
        node_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "10",
            "shape": "box",
            "style": "filled,rounded",
            "penwidth": "1.5",
        },
        edge_attr={
            "fontname": "Noto Sans CJK SC",
            "fontsize": "9",
        },
    )

    # Schema definition
    dot.node("schema_def", "1. Define Schema\nJSON Schema", fillcolor="#e0e7ff", color="#6366f1")

    # Prompt generation
    dot.node(
        "prompt_gen", "2. Generate Prompt\nSystem + Format + Schema", fillcolor="#d1fae5", color="#10b981"
    )

    # LLM call
    dot.node("llm_call", "3. Call LLM\nGet raw output", fillcolor="#fef3c7", color="#f59e0b")

    # Validation check
    dot.node("validate_check", "4. Validate Output\nAgainst Schema", fillcolor="#e0e7ff", color="#6366f1")

    # Valid path
    dot.node("valid_output", "✓ Valid Output\nReturn structured data", fillcolor="#d1fae5", color="#10b981", shape="box3d")

    # Fix path
    dot.node("fix_output", "5. Fix Output\nParse → Repair → Fill → Coerce", fillcolor="#fce7f3", color="#ec4899")
    dot.node("revalidate", "6. Re-validate\nCheck schema compliance", fillcolor="#e0e7ff", color="#6366f1")
    dot.node("llm_fix", "7. LLM-based Fix\n(Optional, with LLM client)", fillcolor="#fef3c7", color="#f59e0b", style="filled,dashed,rounded")
    dot.node("default_fallback", "8. Fallback\nReturn defaults", fillcolor="#f3e8ff", color="#a855f7", style="filled,dashed,rounded")

    # Edges - main flow
    dot.edge("schema_def", "prompt_gen", label="Schema", arrowhead="vee")
    dot.edge("prompt_gen", "llm_call", label="Prompt", arrowhead="vee")
    dot.edge("llm_call", "validate_check", label="Raw output", arrowhead="vee")

    # Edges - validation decision
    dot.edge("validate_check", "valid_output", label="Valid", arrowhead="vee", color="#22c55e")

    # Edges - fix loop
    dot.edge("validate_check", "fix_output", label="Invalid", arrowhead="vee", color="#ef4444")
    dot.edge("fix_output", "revalidate", label="Fixed data", arrowhead="vee")
    dot.edge("revalidate", "valid_output", label="Valid", arrowhead="vee", color="#22c55e")
    dot.edge("revalidate", "llm_fix", label="Still invalid", arrowhead="vee", color="#ef4444", style="dashed")
    dot.edge("llm_fix", "fix_output", label="Retry", arrowhead="vee", style="dashed", color="#f59e0b")
    dot.edge("revalidate", "default_fallback", label="Max retries\nexceeded", arrowhead="vee", color="#a855f7", style="dashed")

    os.makedirs(DIAGRAMS_DIR, exist_ok=True)
    output_path = os.path.join(DIAGRAMS_DIR, "workflow")
    dot.render(output_path, cleanup=True)
    print(f"Workflow diagram saved to: {output_path}.png")


def main():
    """Generate all diagrams."""
    print("=" * 60)
    print("StructLLM Architecture Diagram Generator")
    print("=" * 60)
    print()

    print("Creating system architecture diagram...")
    create_system_architecture()

    print()
    print("Creating workflow diagram...")
    create_workflow()

    print()
    print("=" * 60)
    print(f"All diagrams generated in: {DIAGRAMS_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
