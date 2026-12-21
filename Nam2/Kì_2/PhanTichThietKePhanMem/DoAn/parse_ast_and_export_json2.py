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

# === HÀM PHÂN TÍCH 1 FILE PYTHON TRẢ VỀ CLASS LIST ===
def parse_python_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read()

        tree = ast.parse(source_code)
        visitor = SimpleClassVisitor()
        visitor.visit(tree)
        return visitor.classes

    except Exception as e:
        print(f"Lỗi khi parse {file_path}: {e}")
        return []

# === DUYỆT TOÀN BỘ CÁC PROJECT TRONG RAW_CODE VÀ GỘP KẾT QUẢ ===
def main():
    for project_name in tqdm(os.listdir(RAW_CODE_DIR), desc="Đang xử lý dự án"):
        project_path = os.path.join(RAW_CODE_DIR, project_name)
        if not os.path.isdir(project_path):
            continue

        all_classes = []

        for root, dirs, files in os.walk(project_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    class_info = parse_python_file(file_path)
                    all_classes.extend(class_info)

        # Lưu kết quả vào file JSON cho mỗi project
        output_file = os.path.join(PARSED_AST_DIR, f"{project_name}.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_classes, f, indent=2, ensure_ascii=False)

    print(f"✅ Đã lưu AST từng project vào thư mục: {PARSED_AST_DIR}/")

if __name__ == '__main__':
    main()
