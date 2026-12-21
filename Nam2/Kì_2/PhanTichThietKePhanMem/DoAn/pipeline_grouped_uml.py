import json
import os
from collections import defaultdict
from src.uml_generator import generate_class_block

def generate_grouped_uml(json_path, output_dir="data/uml_grouped/"):
    os.makedirs(output_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        nested_data = json.load(f)

    # Gom nhóm theo file
    file_to_classes = defaultdict(list)
    all_class_names = set()

    for sublist in nested_data:
        for item in sublist:
            class_name = item.get("class")
            if class_name:
                file = item.get("file", "unknown_file").replace(".json", "")
                file_to_classes[file].append(item)
                all_class_names.add(class_name)

    # Sinh UML cho từng file
    for file_name, class_items in file_to_classes.items():
        lines = ["@startuml"]

        # Khối class
        for class_info in class_items:
            lines.append(generate_class_block(class_info))

        # Mối quan hệ (nếu class A có thuộc tính là tên class khác → vẽ liên kết)
        for class_info in class_items:
            src_class = class_info["class"]
            for attr in class_info.get("attributes", []):
                if attr in all_class_names and attr != src_class:
                    lines.append(f"{src_class} --> {attr}")

        lines.append("@enduml")

        # Ghi ra file
        output_path = os.path.join(output_dir, f"{file_name}.puml")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"✅ Generated UML for file: {file_name}")

generate_grouped_uml("data\extracted\project_10.json")