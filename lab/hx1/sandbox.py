"""Static check of a candidate module before it is executed (HX1 protocol, 'Sandbox')."""
import ast

ALLOWED_IMPORTS = {"numpy", "scipy", "math", "itertools", "functools", "collections", "heapq", "random",
                   "dataclasses", "typing", "bisect", "statistics", "time", "re", "jax"}
BANNED_NAMES = {"open", "exec", "eval", "compile", "__import__", "getattr", "setattr", "delattr", "globals",
                "locals", "vars", "breakpoint", "input", "memoryview", "__builtins__"}


def check(code: str) -> str | None:
    """None if the code passes, else a one-line reason."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"syntax error: {e}"
    has_search = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    return f"import not allowed: {a.name}"
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                return f"import not allowed: {node.module}"
        elif isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return f"underscore attribute not allowed: {node.attr}"
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            return f"name not allowed: {node.id}"
        elif isinstance(node, ast.FunctionDef) and node.name == "search" and node in tree.body:
            has_search = True
    return None if has_search else "no top-level function search(ctx)"
