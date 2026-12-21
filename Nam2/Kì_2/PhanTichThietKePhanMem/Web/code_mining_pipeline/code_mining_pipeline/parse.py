import ast
import os
import json
from code_mining_pipeline.utils.logging import get_logger

log = get_logger(__name__)

class ASTProcessor:
    """
    Process Python source files into JSON AST representations.
    """
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = input_dir
        self.output_dir = output_dir

    def run(self):
        """Walk input_dir, parse each .py file, and save AST JSON to output_dir."""
        for root, _, files in os.walk(self.input_dir):
            for fname in files:
                if not fname.endswith('.py'):
                    continue
                src_path = os.path.join(root, fname)
                rel_path = os.path.relpath(src_path, self.input_dir)
                print(f"Processing {src_path} -> {rel_path}")
                # project_name is first part of rel_path
                parts = rel_path.split(os.sep)
                project = parts[0] if len(parts) > 1 else ''           
                subdir = os.path.join(*parts[1:-1]) if len(parts) > 2 else ''
                dst_dir = os.path.join(self.output_dir, project, subdir)
                self._parse_and_save(src_path, dst_dir)

    def _parse_and_save(self, src_path: str, dst_dir: str):
        try:
            with open(src_path, 'r', encoding='utf-8') as f:
                source = f.read()
            tree = ast.parse(source, filename=src_path)
            ast_dict = self._ast_to_dict(tree)
            os.makedirs(dst_dir, exist_ok=True)
            out_file = os.path.join(dst_dir, os.path.basename(src_path).replace('.py', '.json'))
            with open(out_file, 'w', encoding='utf-8') as out:
                json.dump(ast_dict, out, indent=2, ensure_ascii=False)
            log.info("Parsed AST: %s -> %s", src_path, out_file)
        except Exception as e:
            log.error("Failed to parse %s: %s", src_path, e, exc_info=True)

    def _ast_to_dict(self, node):
        """
        Recursively convert AST node or list into serializable dict/list.
        """
        if isinstance(node, ast.AST):
            result = {'_type': node.__class__.__name__}
            for field in node._fields:
                try:
                    value = getattr(node, field)
                    result[field] = self._ast_to_dict(value)
                except Exception as ex:
                    result[field] = f"[Error: {ex}]"
            return result
        elif isinstance(node, list):
            return [self._ast_to_dict(item) for item in node]
        else:
            # primitives or others
            if isinstance(node, (str, int, float, bool)) or node is None:
                return node
            try:
                json.dumps(node)
                return node
            except Exception:
                return str(node)


def run(input_dir: str, output_dir: str):
    """Entry-point for parsing: create ASTProcessor and execute."""
    processor = ASTProcessor(input_dir, output_dir)
    processor.run()
