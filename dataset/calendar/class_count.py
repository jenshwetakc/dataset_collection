import csv
from collections import Counter
from pathlib import Path

OUTPUT_DIR = Path("/Users/shwetakc/pythonProject3/social_media/calendar/output")
CSV_PATH = OUTPUT_DIR / "class_annotation_counts.csv"

CLASS_NAMES = {
    "big_components": {
        0: "section",
        1: "card",
        2: "app_bar",
        3: "navigation_bar",
        4: "bottom_sheet",
        5: "dialog",
        6: "image",
        7: "video",
        8: "map",
        9: "status_bar",
    },
    "small_elements": {
        0: "icon / system_icon",
        1: "button",
        2: "avatar",
        3: "input_field",
        4: "search_bar",
        5: "badge",
        6: "progress_bar / slider",
        7: "selection_indicator",
        8: "tab",
        9: "switch",
        10: "emoji",
        11: "checkbox",
        12: "chip",
        13: "logo",
    },
}

if not OUTPUT_DIR.is_dir():
    raise SystemExit(f"Output directory not found: {OUTPUT_DIR}")

rows = []
overall_counts = {category: Counter() for category in CLASS_NAMES}
overall_files = Counter()
overall_malformed = Counter()
brand_dirs = sorted(path for path in OUTPUT_DIR.iterdir() if path.is_dir())

for brand_dir in brand_dirs:
    for category, class_names in CLASS_NAMES.items():
        labels_dir = brand_dir / "viewport" / "annotations" / category / "labels"
        label_files = sorted(labels_dir.rglob("*.txt")) if labels_dir.is_dir() else []

        counts = Counter()
        malformed_lines = 0

        for label_file in label_files:
            with label_file.open("r", encoding="utf-8") as f:
                for line in f:
                    fields = line.split()
                    if not fields:
                        continue
                    try:
                        class_id = int(fields[0])
                    except ValueError:
                        malformed_lines += 1
                        continue
                    counts[class_id] += 1

        overall_counts[category].update(counts)
        overall_files[category] += len(label_files)
        overall_malformed[category] += malformed_lines

        unexpected_ids = sorted(set(counts) - set(class_names))
        observed_ids = sorted(class_id for class_id, count in counts.items() if count > 0)

        # Per-class rows, including expected classes with zero annotations.
        for class_id, class_name in class_names.items():
            rows.append({
                "row_type": "brand_class",
                "brand": brand_dir.name,
                "category": category,
                "class_id": class_id,
                "class_name": class_name,
                "annotation_count": counts[class_id],
                "label_files": len(label_files),
                "observed_class_ids": "",
                "unexpected_class_ids": "",
                "malformed_lines": malformed_lines,
                "alignment_status": (
                    "OK" if label_files else "NO LABEL FILES"
                ),
            })

        # Unexpected IDs are included explicitly so they are easy to spot.
        for class_id in unexpected_ids:
            rows.append({
                "row_type": "brand_class",
                "brand": brand_dir.name,
                "category": category,
                "class_id": class_id,
                "class_name": "UNEXPECTED CLASS ID",
                "annotation_count": counts[class_id],
                "label_files": len(label_files),
                "observed_class_ids": "",
                "unexpected_class_ids": "",
                "malformed_lines": malformed_lines,
                "alignment_status": "ERROR: ID not in mapping",
            })

        rows.append({
            "row_type": "brand_summary",
            "brand": brand_dir.name,
            "category": category,
            "class_id": "",
            "class_name": "TOTAL",
            "annotation_count": sum(counts.values()),
            "label_files": len(label_files),
            "observed_class_ids": ", ".join(map(str, observed_ids)),
            "unexpected_class_ids": ", ".join(map(str, unexpected_ids)),
            "malformed_lines": malformed_lines,
            "alignment_status": (
                "ERROR: check IDs/files"
                if unexpected_ids or malformed_lines or not label_files
                else "IDs align with mapping"
            ),
        })

# Overall per-class totals and a summary for each category.
for category, class_names in CLASS_NAMES.items():
    counts = overall_counts[category]
    unexpected_ids = sorted(set(counts) - set(class_names))
    observed_ids = sorted(class_id for class_id, count in counts.items() if count > 0)

    for class_id, class_name in class_names.items():
        rows.append({
            "row_type": "overall_class",
            "brand": "ALL_BRANDS",
            "category": category,
            "class_id": class_id,
            "class_name": class_name,
            "annotation_count": counts[class_id],
            "label_files": overall_files[category],
            "observed_class_ids": "",
            "unexpected_class_ids": "",
            "malformed_lines": overall_malformed[category],
            "alignment_status": "OK",
        })

    for class_id in unexpected_ids:
        rows.append({
            "row_type": "overall_class",
            "brand": "ALL_BRANDS",
            "category": category,
            "class_id": class_id,
            "class_name": "UNEXPECTED CLASS ID",
            "annotation_count": counts[class_id],
            "label_files": overall_files[category],
            "observed_class_ids": "",
            "unexpected_class_ids": "",
            "malformed_lines": overall_malformed[category],
            "alignment_status": "ERROR: ID not in mapping",
        })

    rows.append({
        "row_type": "overall_summary",
        "brand": "ALL_BRANDS",
        "category": category,
        "class_id": "",
        "class_name": "TOTAL",
        "annotation_count": sum(counts.values()),
        "label_files": overall_files[category],
        "observed_class_ids": ", ".join(map(str, observed_ids)),
        "unexpected_class_ids": ", ".join(map(str, unexpected_ids)),
        "malformed_lines": overall_malformed[category],
        "alignment_status": (
            "ERROR: check IDs"
            if unexpected_ids or overall_malformed[category]
            else "IDs align with mapping"
        ),
    })

CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

columns = [
    "row_type",
    "brand",
    "category",
    "class_id",
    "class_name",
    "annotation_count",
    "label_files",
    "observed_class_ids",
    "unexpected_class_ids",
    "malformed_lines",
    "alignment_status",
]

with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

print(f"CSV saved to: {CSV_PATH}")