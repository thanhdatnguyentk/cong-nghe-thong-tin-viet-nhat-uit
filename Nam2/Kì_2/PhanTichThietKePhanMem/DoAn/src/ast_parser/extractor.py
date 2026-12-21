import json
import os

class ASTFeatureExtractor:
    def __init__(self, ast_base_path, output_path):
        self.ast_base_path = ast_base_path
        self.output_path = output_path

    def extract_from_all_projects(self):
        for project_name in os.listdir(self.ast_base_path):
            project_dir = os.path.join(self.ast_base_path, project_name)
            if os.path.isdir(project_dir):
                print(f"📦 Đang xử lý project: {project_name}")
                features = self.extract_project(project_dir)
                self.save_features(project_name, features)

    def extract_project(self, project_dir):
        extracted = []
        for file in os.listdir(project_dir):
            if file.endswith('.json'):
                file_path = os.path.join(project_dir, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    try:
                        ast_data = json.load(f)
                        features = self.extract_class_info(ast_data)
                        
                         # === Lấy tên project và file từ đường dẫn ===
                        rel_path = os.path.relpath(file_path, project_dir)
                        parts = rel_path.split(os.sep)
                        project_name = project_dir
                        file_name = parts[1] if len(parts) > 1 else file

                        for feature in features:
                            feature['project'] = project_name
                            feature['file'] = file_name
                            extracted.append(features)
                    except Exception as e:
                        print(f"[x] Lỗi đọc {file_path}: {e}")
        return extracted

    def extract_class_info(self, ast_data):
        results = []

        body = ast_data.get("body", [])
        for node in body:
            # Nếu là định nghĩa hàm (FunctionDef) nằm trực tiếp trong module
            if "name" in node and "args" in node:
                method_name = node["name"]
                results.append({
                    "class": None,
                    "methods": [method_name],
                    "attributes": []
                })
            elif "_type" in node and node["_type"] == "ClassDef":
                if isinstance(ast_data, dict) and ast_data.get('_type') == 'Module':
                    for node in ast_data.get('body', []):
                        if node.get('_type') == 'ClassDef':
                            class_name = node.get('name')
                            methods = []
                            attributes = []
                            for item in node.get('body', []):
                                if item.get('_type') == 'FunctionDef':
                                    methods.append(item.get('name'))
                                elif item.get('_type') in ('Assign', 'AnnAssign'):
                                    attr = self._extract_attribute(item)
                                    if attr:
                                        attributes.append(attr)
                            results.append({
                                "class": class_name,
                                "methods": methods,
                                "attributes": attributes
                            })
        return results

    def _extract_attribute(self, node):
        if node['_type'] == 'Assign' and 'targets' in node:
            return node['targets'][0].get('id')
        elif node['_type'] == 'AnnAssign' and 'target' in node:
            return node['target'].get('id')
        return None

    def save_features(self, project_name, features):
        os.makedirs(self.output_path, exist_ok=True)
        out_file = os.path.join(self.output_path, f"{project_name}.json")
        with open(out_file, 'w', encoding='utf-8') as f:
            json.dump(features, f, indent=2, ensure_ascii=False)
        print(f"✅ Đã lưu: {out_file}")

    def load_features(self, json_path):
        """
        Load danh sách đặc trưng đã trích xuất từ file JSON.
        
        Args:
            json_path (str): Đường dẫn đến file JSON lưu features.
            
        Returns:
            list[dict]: Danh sách các dict chứa thông tin class, method, attribute, project, file
        """
        with open(json_path, 'r', encoding='utf-8') as f:
            features = json.load(f)
        return features
