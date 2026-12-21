import ast
import os
import json
from tqdm import tqdm

# === CẤU HÌNH ===
RAW_CODE_DIR = 'data/raw_code'
PARSED_AST_DIR = 'data/parsed_ast'
os.makedirs(PARSED_AST_DIR, exist_ok=True)



# === VISITOR CLASS ĐỂ TRÍCH XUẤT CLASS, METHOD, THUỘC TÍNH ===
class SimpleClassVisitor(ast.NodeVisitor):
    def __init__(self):
        self.classes = []

    def visit_ClassDef(self, node):
        class_info = {
            "class": node.name,
            "attributes": [],
            "methods": []
        }

        for stmt in node.body:
            if isinstance(stmt, ast.FunctionDef):
                class_info["methods"].append(stmt.name)
            elif isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        class_info["attributes"].append(target.id)
            elif isinstance(stmt, ast.AnnAssign):
                if isinstance(stmt.target, ast.Name):
                    class_info["attributes"].append(stmt.target.id)

        self.classes.append(class_info)
        self.generic_visit(node)


# === HÀM XỬ LÝ MỖI FILE PYTHON ===
def parse_python_file(file_path, output_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read()

        tree = ast.parse(source_code)
        visitor = SimpleClassVisitor()
        visitor.visit(tree)

        with open(output_path, 'w', encoding='utf-8') as out:
            json.dump(visitor.classes, out, indent=2, ensure_ascii=False)

    except Exception as e:
        print(f"Lỗi khi parse {file_path}: {e}")



# === DUYỆT TOÀN BỘ FILE TRONG RAW_CODE/ VÀ XỬ LÝ ===
def main():
    for root, dirs, files in os.walk(RAW_CODE_DIR):
        for file in tqdm(files, desc="Đang phân tích AST"):
            if file.endswith('.py'):
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, RAW_CODE_DIR)
                json_filename = rel_path.replace(os.sep, "_").replace(".py", ".json")
                output_path = os.path.join(PARSED_AST_DIR, json_filename)

                parse_python_file(abs_path, output_path)

    print(f"✅ AST đã được lưu vào: {PARSED_AST_DIR}/")


if __name__ == '__main__':
    main()
