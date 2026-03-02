from models.service_models.hierarchical_doc import SectionNode


def format_node_label(node: SectionNode) -> str:
    if node.label.value == "header" and node.header_type:
        return f"{node.label.value}({node.header_type.value})"
    return node.label.value

def print_ascii_tree(nodes, indent: str = "", is_last: bool = True):
    """
    Print ASCII tree from SectionNode list.
    Supports nested children.
    """
    for idx, node in enumerate(nodes):
        is_last_node = idx == len(nodes) - 1

        branch = "└── " if is_last_node else "├── "
        label = format_node_label(node)
        content_preview = node.content[:50].replace("\n", " ")

        print(f"{indent}{branch}[{label}]: {content_preview}")

        # prepare indent for children
        child_indent = indent + ("    " if is_last_node else "│   ")

        if getattr(node, "children", None):
            print_ascii_tree(node.children, child_indent, is_last_node)