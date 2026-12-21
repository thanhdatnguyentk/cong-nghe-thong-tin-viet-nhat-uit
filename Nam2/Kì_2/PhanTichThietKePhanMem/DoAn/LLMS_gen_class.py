import os, requests
from dotenv import load_dotenv
import json

load_dotenv()
API_TOKEN = os.getenv("ERASER_TOKEN")
url = "https://app.eraser.io/api/render/prompt"


parsed_ast = "data\extracted\project_10.json"

with open(parsed_ast, "r", encoding="utf-8") as f:
    nested_data = json.load(f)
    nested_data = json.dumps(nested_data, ensure_ascii=False)


headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

prompt = """
You are a software engineer. You are given a JSON file that contains the AST of a Python project.
Draw a class diagram for the Python module “[Tên Module hoặc File]”, including:

- Class [Tên Class 1] (decorated with @dataclass or not) with attributes:
    • [attr1]: [type1]
    • [attr2]: [type2]
    • …

- Class [Tên Class 2] (nếu có) với các thuộc tính tương tự.

- Các hàm (standalone functions) và method:
    • [function_or_method_name](parameter1: Type, parameter2: Type, …) -> ReturnType
    • …

Show each class’s fields and the signatures (parameter & return types) of all functions/methods.
This is the JSON file:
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
with open("diagram.png", "wb") as f:
    f.write(img.content)


