import ast
import os
import json
from pathlib import Path

PROJECT_DIR = Path(".")   # τρέξ' το μέσα από τον φάκελο του project

# Αγνόησε φακέλους που δεν μας νοιάζουν
IGNORE_DIRS = {
    ".git", "__pycache__", ".ipynb_checkpoints", "venv", ".venv",
    "env", "node_modules", "dist", "build"
}

imports = set()

def scan_py_file(file_path: Path):
    try:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split(".")[0])
    except Exception as e:
        print(f"[!] Skip PY {file_path}: {e}")

def scan_ipynb_file(file_path: Path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            nb = json.load(f)

        code = []
        for cell in nb.get("cells", []):
            if cell.get("cell_type") == "code":
                code.append("".join(cell.get("source", [])))

        full_code = "\n".join(code)
        tree = ast.parse(full_code)

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split(".")[0])
    except Exception as e:
        print(f"[!] Skip IPYNB {file_path}: {e}")

for root, dirs, files in os.walk(PROJECT_DIR):
    dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

    for file in files:
        path = Path(root) / file
        if file.endswith(".py"):
            scan_py_file(path)
        elif file.endswith(".ipynb"):
            scan_ipynb_file(path)

# Φιλτράρουμε standard library modules όσο γίνεται
stdlib_like = {
    "os", "sys", "re", "math", "json", "time", "datetime", "random",
    "pathlib", "collections", "itertools", "subprocess", "typing",
    "csv", "sqlite3", "hashlib", "logging", "functools", "string",
    "glob", "shutil", "tempfile", "pickle", "urllib", "ast"
}

third_party = sorted([imp for imp in imports if imp not in stdlib_like])

with open("used_imports.txt", "w", encoding="utf-8") as f:
    for imp in third_party:
        f.write(imp + "\n")

print("Done. Saved to used_imports.txt")
print("\nDetected third-party imports:")
for imp in third_party:
    print("-", imp)