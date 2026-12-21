import json
import os
from src.uml_generator import generate_class_block

def generate_full_project_uml(json_path, output_path="data/uml/full_project_uml.puml"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        nested_data = json.load(f)

    lines = ["@startuml"]
    all_classes = []
    class_names = set()

    # Duyệt tất cả class và ghi block
    for sublist in nested_data:
        for item in sublist:
            class_name = item.get("class")
            if class_name:
                class_names.add(class_name)
                all_classes.append(item)
                lines.append(generate_class_block(item))

    # Vẽ mối liên hệ (A --> B nếu class A có thuộc tính trùng với tên class B)
    for item in all_classes:
        src_class = item["class"]
        for attr in item.get("attributes", []):
            if attr in class_names and attr != src_class:
                lines.append(f"{src_class} --> {attr}")

    lines.append("@enduml")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ UML sơ đồ toàn dự án đã được lưu tại: {output_path}")

generate_full_project_uml("data/extracted/project_11.json")