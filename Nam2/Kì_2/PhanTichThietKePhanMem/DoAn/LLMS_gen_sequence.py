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
with open("diagram.png", "wb") as f:
    f.write(img.content)

