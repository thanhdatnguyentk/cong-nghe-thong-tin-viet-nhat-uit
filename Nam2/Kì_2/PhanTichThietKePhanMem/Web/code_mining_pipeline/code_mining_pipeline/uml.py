import os, json
from .uml_generator import generate_class_diagram, generate_sequence_diagram

def batch_generate(features_dir: str, out_dir: str, kind: str, mode: str):
    """
    kind in ['class', 'sequence']
    mode in ['full']
    """
    os.makedirs(out_dir, exist_ok=True)

    # Full project: merge all JSONs then generate one diagram
    if mode == 'full':
        all_feats = []
        # for fname in os.listdir(features_dir):
        #     if not fname.endswith('.json'):
        #         continue
        #     path = os.path.join(features_dir, fname)
        #     try:
        #         feats = json.load(open(path, 'r', encoding='utf-8'))
        #         all_feats.extend(feats)
        #     except Exception:
        #         continue
        feats = json.load(open(features_dir, 'r', encoding='utf-8'))
        all_feats.extend(feats)
        tmp_json = os.path.join(out_dir, 'all_features.json')
        with open(tmp_json, 'w', encoding='utf-8') as f:
            json.dump(all_feats, f, indent=2, ensure_ascii=False)
        output_puml = os.path.join(out_dir, f'{kind}_diagram_full.png')
        if kind == 'class':
            generate_class_diagram(tmp_json, output_puml)
        else:
            generate_sequence_diagram(tmp_json, output_puml)

    # # 2) GROUPED
    # # Grouped: one diagram per JSON file, output under subfolder with same base name
    # elif mode == 'grouped':
    #     for fname in os.listdir(features_dir):
    #         if not fname.endswith('.json'):
    #             continue
    #         base = os.path.splitext(fname)[0]
    #         path = os.path.join(features_dir, fname)
    #         group_out = os.path.join(out_dir, base)
    #         os.makedirs(group_out, exist_ok=True)
    #         output_puml = os.path.join(group_out, f'{base}_{kind}.puml')
    #         if kind == 'class':
    #             generate_class_diagram(path, output_puml)
    #         else:
    #             generate_sequence_diagram(path, output_puml)

    # # 3) INDIVIDUAL
    # # Individual: one diagram per JSON file in the output directory
    # elif mode == 'individual':
    #     for fname in os.listdir(features_dir):
    #         if not fname.endswith('.json'):
    #             continue
    #         base = os.path.splitext(fname)[0]
    #         path = os.path.join(features_dir, fname)
    #         output_puml = os.path.join(out_dir, f'{base}_{kind}.puml')
    #         if kind == 'class':
    #             generate_class_diagram(path, output_puml)
    #         else:
    #             generate_sequence_diagram(path, output_puml)

    else:
        raise ValueError(f"Unknown mode: {mode}")

def run(features_dir: str, out_dir: str, kind: str = 'class', mode: str = 'full'):
    """

    Entry point: batch generate UML diagrams.
    :param features_dir: Directory containing feature JSON files.
    :param out_dir: Directory to store .puml diagrams.
    :param kind: Diagram type ('class'/'sequence').
    :param mode: Generation mode ('full'/'grouped'/'individual').
    """
    batch_generate(features_dir, out_dir, kind, mode)
    print(f"Generating {kind} diagrams in {mode} mode...")
