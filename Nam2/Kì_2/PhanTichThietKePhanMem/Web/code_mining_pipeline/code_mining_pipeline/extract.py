import os
import json
from code_mining_pipeline.utils.logging import get_logger

log = get_logger(__name__)

class ASTFeatureExtractor:
    """
    Extract class/method/attribute features from AST JSON files.
    """
    def __init__(self, ast_base_path: str, output_path: str):
        self.ast_base_path = ast_base_path
        self.output_path = output_path

    def run(self):
        """Process all projects under ast_base_path and save features to output_path."""
        # for project_name in os.listdir(self.ast_base_path):
        #     project_dir = os.path.join(self.ast_base_path, project_name)
        #     if not os.path.isdir(project_dir):
        #         continue
        #     log.info("Processing project: %s", project_name)
        #     features = self._extract_project(project_dir)
        #     self._save_features(project_name, features)

        project_dir = os.path.join(self.ast_base_path)
        log.info("Processing project: %s", project_dir)
        features = self._extract_project(project_dir)
        self._save_features(project_dir.split(os.sep)[-1], features)

    def _extract_project(self, project_dir: str) -> list:
        """Extract features from all AST JSON files in a project directory."""
        extracted = []
        for root, _, files in os.walk(project_dir):
            for fname in files:
                if not fname.endswith('.json'):
                    continue
                file_path = os.path.join(root, fname)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        ast_data = json.load(f)
                except Exception as e:
                    log.error("Failed to read AST JSON %s: %s", file_path, e)
                    continue

                # extract feature dicts
                features = self._extract_class_info(ast_data)
                # annotate with project and file relative path
                rel_file = os.path.relpath(file_path, project_dir)
                for feat in features:
                    feat['project'] = project_dir
                    feat['file'] = rel_file
                    extracted.append(feat)
        return extracted

    def _extract_class_info(self, ast_data: dict) -> list:
        """Return list of feature dicts: {'class':str|None,'methods':[], 'attributes':[]}"""
        results = []
        # module-level body
        body = ast_data.get('body', [])
        for node in body:
            # standalone function
            if node.get('_type') == 'FunctionDef':
                results.append({
                    'class': None,
                    'methods': [node.get('name')],
                    'attributes': []
                })
            # class definition
            elif node.get('_type') == 'ClassDef':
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
                    'class': class_name,
                    'methods': methods,
                    'attributes': attributes
                })
        return results

    def _extract_attribute(self, node: dict) -> str | None:
        """Get attribute name from Assign or AnnAssign node dict."""
        if node.get('_type') == 'Assign':
            targets = node.get('targets', [])
            if targets and isinstance(targets[0], dict):
                return targets[0].get('id')
        elif node.get('_type') == 'AnnAssign':
            target = node.get('target')
            if isinstance(target, dict):
                return target.get('id')
        return None

    def _save_features(self, project_name: str, features: list) -> None:
        """Save extracted features list as JSON named by project_name under output_path."""
        os.makedirs(self.output_path, exist_ok=True)
        out_file = os.path.join(self.output_path, f"{project_name}.json")
        try:
            with open(out_file, 'w', encoding='utf-8') as f:
                json.dump(features, f, indent=2, ensure_ascii=False)
            log.info("Saved features: %s (count=%d)", out_file, len(features))
        except Exception as e:
            log.error("Failed to save features %s: %s", out_file, e)


def run(ast_dir: str, out_dir: str) -> None:
    """Entry point: extract features from ASTs under ast_dir to out_dir."""
    extractor = ASTFeatureExtractor(ast_dir, out_dir)
    extractor.run()
