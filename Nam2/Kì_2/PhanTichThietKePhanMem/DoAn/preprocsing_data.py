import json
def convert_to_text_nested(nested_feature_list):
    """
    Chuyển dữ liệu từ list lồng list → list dòng mô tả text,
    và bỏ qua những item không có class (class = null)
    """
    data = []

    for sublist in nested_feature_list:
        for item in sublist:
            if item.get("class") is None:
                continue  # Bỏ qua những đoạn không có class
            
            if item.get("attributes") == None:
                continue  # Bỏ qua những đoạn không có attributes

            if item.get("methods") == None:
                continue
            
            project = item.get('project', 'unknown_project')
            file = item.get('file', 'unknown_file')
            class_name = item.get('class', 'UnknownClass')
            methods = " ".join(item.get('methods', []))
            attributes = " ".join(item.get('attributes', []))
            text = f"[{project}], [{file}], class {class_name} has methods: {methods} and attributes: {attributes}"
            data.append(text)

    return data

def save_text_to_file(text_data, path="data/extracted/uml_text_dataset.txt"):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        for line in text_data:
            f.write(line + "\n")
PATH = "data/extracted/"
# duyêt qua các file json trong thư mục data/extracted
import os
import json
import glob

# Lấy danh sách tất cả các file JSON trong thư mục
json_files = glob.glob(os.path.join(PATH, "*.json"))

for json_file in json_files:
    # Load dữ liệu từ file JSON
    with open(json_file, "r", encoding="utf-8") as f:
        nested_features = json.load(f)

    # Chuyển sang text
    text_data = convert_to_text_nested(nested_features)

    # Lưu vào file text
    output_file = os.path.splitext(os.path.basename(json_file))[0] + "_text.txt"
    output_path = os.path.join(PATH, output_file)
    save_text_to_file(text_data, path=output_path)
    print(f"Saved text data to {output_path}")
