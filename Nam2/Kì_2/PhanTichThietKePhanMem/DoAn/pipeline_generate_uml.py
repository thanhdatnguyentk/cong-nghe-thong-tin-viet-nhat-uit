import json
import os
from src.uml_generator import generate_class_uml

def generate_uml_from_extracted_json(json_path, output_dir="data/uml_generation/"):
    os.makedirs(output_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        nested_data = json.load(f)

    counter = 0
    for sublist in nested_data:
        for item in sublist:
            if item.get("class") is None:
                continue  # Bỏ những hàm không thuộc class

            uml_code = generate_class_uml(item)
            file_name = f"{item['class']}_{counter}.puml"
            output_path = os.path.join(output_dir, file_name)

            with open(output_path, "w", encoding="utf-8") as out:
                out.write(uml_code)

            counter += 1
            print(f"✅ Saved UML for class '{item['class']}' → {output_path}")

# Chạy thử
generate_uml_from_extracted_json("data\extracted\project_10.json")
