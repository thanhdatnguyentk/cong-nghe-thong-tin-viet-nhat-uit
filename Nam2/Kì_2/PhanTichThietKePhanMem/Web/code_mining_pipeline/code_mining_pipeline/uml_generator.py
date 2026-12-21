import os, requests
from dotenv import load_dotenv
import json


load_dotenv()
API_TOKEN = os.getenv("ERASER_TOKEN")
url = "https://app.eraser.io/api/render/prompt"

def generate_class_diagram(json_path, output_path="data/uml/class_diagram.puml"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        nested_data = json.load(f)
        nested_data = json.dumps(nested_data, ensure_ascii=False)

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    prompt = """
    You are a software engineer. You are given a JSON file that contains the AST of a Python project.
    Generate a UML class diagram from this JSON AST of a Flask web project:

    Instructions:
    1. For each element in the array:
    – If `"class"` is non-null, draw a UML class named exactly as its value, and list all `"attributes"` (as properties) and `"methods"` (as operations) inside.
    – If `"class"` is null, treat it as a module/package: draw a package box labeled by its `"file"` (or the filename without extension) and list its `"methods"` inside as functions.
    2. Organize all classes/packages into a hierarchy matching their `"project"` paths (e.g. group them under folders).
    3. Use a clean layout with pastel-blue highlights (boxes, headers, connectors).
    4. Don’t draw inheritance or associations unless explicitly present in the JSON.
    5. Export the diagram as a PNG.

    Here’s the JSON to feed in:
    """ + nested_data


    payload = {
        "theme": "dark",
        "mode": "standard",
        "diagramType": "entity-relationship-diagram",
        "text": prompt.strip()
    } 

    
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    print("Diagram PNG URL:", data["imageUrl"])

    # Nếu muốn lưu file:
    img = requests.get(data["imageUrl"])
    with open(output_path, "wb") as f:
        f.write(img.content)
    
    print(f"Class diagram have save as: {output_path}")

    
def generate_sequence_diagram(json_path, output_path="data/uml/sequence_diagram.puml"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        nested_data = json.load(f)
        nested_data = json.dumps(nested_data, ensure_ascii=False)

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    prompt = """ 
    You are a software engineer. You are given a JSON file that contains the AST of a Python project.
    Draw a sequence diagram illustrating the execution flow in the Python module “[Tên Module hoặc File]”:

    1. [Actor hoặc __main__] calls [Function A] with [tham số…].
    2. [Function A] → [Library/Service X] (e.g. requests.get("…"), os.listdir(…), v.v.).
    3. [Library/Service X] returns [Kết quả], then [Function A] calls [tiếp hành động…].
    4. [Function A] loops over […], extracts […], builds […], và lưu vào […]. 
    5. [Function A] returns […]. 
    6. [Actor hoặc __main__] calls [Function B] with […], which:
    - [Bước xử lý 1]
    - [Bước xử lý 2]
    - [Kết quả đầu ra…].
    """ + nested_data



    payload = {
        "theme": "dark",
        "mode": "standard",
        "diagramType": "sequence-diagram",
        "text": prompt.strip()
    }
    
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    print("Diagram PNG URL:", data["imageUrl"])

    # Nếu muốn lưu file:
    img = requests.get(data["imageUrl"])
    with open(output_path, "wb") as f:
        f.write(img.content)
    print(f"Sequence diagram have save: {output_path}")