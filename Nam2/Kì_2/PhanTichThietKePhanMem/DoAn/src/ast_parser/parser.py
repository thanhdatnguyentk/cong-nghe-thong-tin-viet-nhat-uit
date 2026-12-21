import ast
import os
import json

class ASTProcessor:
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir

    def process_files(self):
        for root, _, files in os.walk(self.input_dir):
            for file in files:
                if file.endswith('.py'):
                    full_path = os.path.join(root, file)

                    # Tìm tên project (tên thư mục con của raw_code)
                    rel_path = os.path.relpath(full_path, self.input_dir)
                    project_name = rel_path.split(os.sep)[0]

                    # Tạo thư mục project tương ứng trong output
                    project_output_dir = os.path.join(self.output_dir, project_name)
                    os.makedirs(project_output_dir, exist_ok=True)

                    self.parse_and_save_ast(full_path, project_output_dir)

    def parse_and_save_ast(self, filepath, output_dir):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                code = f.read()
                tree = ast.parse(code, filename=filepath)
                ast_dict = self.ast_to_dict(tree)

            filename = os.path.basename(filepath).replace('.py', '.json')
            output_path = os.path.join(output_dir, filename)

            with open(output_path, 'w', encoding='utf-8') as out:
                json.dump(ast_dict, out, indent=2, ensure_ascii=False)

            print(f"[✓] Parsed: {filepath} -> {output_path}")

        except Exception as e:
            print(f"[x] Error parsing {filepath}: {e}")

    def ast_to_dict(self, node):
        """Chuyển node AST thành dict, xử lý an toàn cho các giá trị không thể serialize"""
        if isinstance(node, ast.AST):
            result = {'_type': node.__class__.__name__}
            for field in node._fields:
                try:
                    value = getattr(node, field)
                    result[field] = self.ast_to_dict(value)
                except Exception as e:
                    result[field] = f"[Error reading field: {e}]"
            return result

        elif isinstance(node, list):
            return [self.ast_to_dict(item) for item in node]

        else:
            try:
                json.dumps(node)  # thử serialize
                return node
            except:
                return f"[Unserializable: {type(node).__name__}]"
