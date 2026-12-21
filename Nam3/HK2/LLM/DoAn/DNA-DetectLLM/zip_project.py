import os
import zipfile

def zipdir(path, ziph):
    for root, dirs, files in os.walk(path):
        # Exclude .git and __pycache__
        if '.git' in dirs:
            dirs.remove('.git')
        if '__pycache__' in dirs:
            dirs.remove('__pycache__')
            
        for file in files:
            file_path = os.path.join(root, file)
            # Add file to zip archive with relative path
            arcname = os.path.relpath(file_path, path)
            ziph.write(file_path, arcname)

if __name__ == '__main__':
    source_dir = 'd:/My/University/Nam3/HK2/LLM/DoAn/DNA-DetectLLM'
    output_filename = 'd:/My/University/Nam3/HK2/LLM/DoAn/DNA-DetectLLM_Colab.zip'
    
    print(f"Creating zip file: {output_filename}")
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipdir(source_dir, zipf)
    print("Done!")
