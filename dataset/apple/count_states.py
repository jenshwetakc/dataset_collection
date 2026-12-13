
import ast
import csv
from pathlib import Path

# This script is inside capcut/generators/
GENERATOR_DIR = Path(__file__).resolve().parent
OUTPUT_CSV = GENERATOR_DIR / "page_states_count.csv"


def extract_states(file_path):
    try:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(file_path))
    except (OSError, UnicodeDecodeError, SyntaxError):
        return []

    results = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            names = [
                target.id
                for target in node.targets
                if isinstance(target, ast.Name)
            ]
            value = node.value

        elif isinstance(node, ast.AnnAssign):
            names = (
                [node.target.id]
                if isinstance(node.target, ast.Name)
                else []
            )
            value = node.value

        else:
            continue

        for name in names:
            if not name.lower().endswith("_states") or value is None:
                continue

            if not isinstance(value, (ast.List, ast.Tuple)):
                continue

            states = [
                item.value
                for item in value.elts
                if isinstance(item, ast.Constant)
                and isinstance(item.value, str)
            ]

            results.append({
                "page": name.rsplit("_", 1)[0].lower(),
                "states_variable": name,
                "state_count": len(states),
                "states": ", ".join(states),
                "file_path": str(file_path.relative_to(GENERATOR_DIR)),
            })

    return results


def main():
    rows = []

    # Search only the current generator directory and its subdirectories.
    for file_path in GENERATOR_DIR.rglob("*"):
        if not file_path.is_file():
            continue

        if file_path == OUTPUT_CSV or file_path == Path(__file__).resolve():
            continue

        rows.extend(extract_states(file_path))

    rows.sort(key=lambda row: (row["page"], row["file_path"]))

    columns = [
        "page",
        "states_variable",
        "state_count",
        "states",
        "file_path",
    ]

    with OUTPUT_CSV.open(
        "w", newline="", encoding="utf-8-sig"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generator directory: {GENERATOR_DIR}")
    print(f"State lists found: {len(rows)}")
    print(f"Total states: {sum(row['state_count'] for row in rows)}")
    print(f"CSV saved to: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
