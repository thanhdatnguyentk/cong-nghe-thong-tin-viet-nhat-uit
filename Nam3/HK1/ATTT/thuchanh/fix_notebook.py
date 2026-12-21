import json
import os

file_path = r"d:\My\University\Nam3\HK1\ATTT\thuchanh\LAB_5-2.ipynb"

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        notebook = json.load(f)

    found = False
    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            source = cell['source']
            if any("def web_traffic(url):" in line for line in source):
                def_idx = -1
                for i, line in enumerate(source):
                    if "def web_traffic(url):" in line:
                        def_idx = i
                        break
                
                if def_idx != -1:
                    # Keep comments and function definition
                    new_source = source[:def_idx+1]
                    # Add return 1. Since source lines in ipynb usually include \n, we add it.
                    new_source.append("  return 1\n")
                    
                    cell['source'] = new_source
                    found = True
                    print("Patched web_traffic function.")
                    break

    if found:
        # Use indent=1 to mimic common ipynb formatting, though exact match isn't guaranteed.
        # It shouldn't break the notebook.
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(notebook, f, indent=1, ensure_ascii=False)
        print("Notebook updated successfully.")
    else:
        print("Could not find the web_traffic cell.")

except Exception as e:
    print(f"Error: {e}")
