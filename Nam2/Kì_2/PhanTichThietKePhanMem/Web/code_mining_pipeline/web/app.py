from flask import Flask, render_template, request, jsonify
import subprocess
import os
from werkzeug.utils import secure_filename
import zipfile

app = Flask(__name__)
# Xác định project root và thư mục upload
PROJECT_ROOT = os.path.abspath(os.path.join(__file__, "..", ".."))
UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'data', 'raw_code')
ALLOWED_EXTENSIONS = {'zip'}
AST_FOLDER = os.path.join(PROJECT_ROOT, 'data', 'ast')
FEATURES_FOLDER = os.path.join(PROJECT_ROOT, 'data', 'features')
UML_FOLDER = os.path.join(PROJECT_ROOT, 'data', 'uml')
METADATA_FILE = os.path.join(PROJECT_ROOT, 'data', 'project_list.json')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Kiểm tra extension
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS



# Trang chính
@app.route('/')
def index():
    """
    Kích hoạt evnironment và chạy trang chính
    """
    # Kích hoạt môi trường ảo
    subprocess.run([ 'nvenv/bin/activate'], shell=True)
    print("Virtual environment activated.")
    # install các thư viện cần thiết
    subprocess.run(['pip', 'install', '-r', 'requirements.txt'], shell=True)
    # python -m pip install click
    subprocess.run(['python', '-m', 'pip', 'install', 'click'], shell=True)
    print("Dependencies installed.")
    return render_template('index.html')

# API chung để chạy từng bước của pipeline với tham số tùy chỉnh
@app.route('/api/pipeline', methods=['POST'])
def run_pipeline():
    data = request.get_json() or {}
    project = data.get('project')  # e.g. 'project_1'
    kind    = data.get('kind', 'class')
    mode    = data.get('mode', 'full')
    outputs = {}

    # 1. Parse step
    parse_cmd = [
        'python', '-m', 'code_mining_pipeline.cli', 'parse',
        '--src-dir', UPLOAD_FOLDER,
        '--dst-dir', AST_FOLDER
    ]
    if project:
        parse_cmd += ['--project', project]
    try:
        res = subprocess.run(parse_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, check=True)
        outputs['parse'] = res.stdout
    except subprocess.CalledProcessError as e:
        return jsonify({'parse_error': e.stderr}), 500

    # 2. Extract features
    extract_cmd = [
        'python', '-m', 'code_mining_pipeline.cli', 'extract',
        '--ast-dir', AST_FOLDER,
        '--out-dir', FEATURES_FOLDER
    ]
    if project:
        extract_cmd += ['--project', project]
    try:
        res = subprocess.run(extract_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, check=True)
        outputs['extract'] = res.stdout
    except subprocess.CalledProcessError as e:
        return jsonify({'extract_error': e.stderr}), 500

    # 3. Generate UML
    uml_cmd = [
        'python', '-m', 'code_mining_pipeline.cli', 'uml',
        '--kind', kind,
        '--mode', mode,
        '--features-dir', FEATURES_FOLDER,
        '--out-dir', UML_FOLDER
    ]
    if project:
        uml_cmd += ['--project', project]
    try:
        res = subprocess.run(uml_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, check=True)
        outputs['uml'] = res.stdout
    except subprocess.CalledProcessError as e:
        return jsonify({'uml_error': e.stderr}), 500

    return jsonify(outputs), 200
@app.route('/api/upload', methods=['POST'])
def upload_code():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type'}), 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)

    # Giải nén
    try:
        with zipfile.ZipFile(save_path, 'r') as z:
            z.extractall(UPLOAD_FOLDER)
    except zipfile.BadZipFile:
        return jsonify({'error': 'Bad zip file'}), 400

    return jsonify({'message': 'Uploaded and extracted to data/raw_code'}), 200

@app.route('/api/clone', methods=['POST'])
def clone_repos():
    data = request.get_json() or {}
    query       = data.get('query', 'python')
    max_results = data.get('max_results', 5)
    cmd = [
    'python', '-m', 'code_mining_pipeline.cli', 'crawl',
    '--query', query,
    '--max-results', str(max_results),
    '--out-dir', UPLOAD_FOLDER,
    '--metadata-file', METADATA_FILE
    ]
    try:
        result = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, check=True)

        print("Repositories cloned successfully.")
        print(result.stdout)
        return jsonify({'output': result.stdout}), 200
    except subprocess.CalledProcessError as e:
        return jsonify({'error': e.stderr}), 500



if __name__ == '__main__':
    app.run(debug=True)
