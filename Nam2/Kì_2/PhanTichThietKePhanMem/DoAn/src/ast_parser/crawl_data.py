import os
import json
import requests
from git import Repo
from tqdm import tqdm
from dotenv import load_dotenv

# === CONFIGURATION ===
load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

RAW_CODE_DIR = 'data/raw_code'
METADATA_FILE = 'data/project_list.json'

# === FUNCTION: Search Repositories ===
def search_github_repos(query, max_results=5):
    repos = []
    url = f"https://api.github.com/search/repositories?q={query}&per_page={max_results}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        data = response.json()
        for item in data['items']:
            repos.append({
                'name': item['name'],
                'url': item['clone_url'],
                'language': item['language'].lower() if item['language'] else 'unknown'
            })
    else:
        print(f"Lỗi khi truy cập GitHub API: {response.status_code}")
    return repos

# === FUNCTION: Clone and organize repo ===
def clone_repo(repo, index):
    repo_dir = os.path.join(RAW_CODE_DIR, f'project_{index}')
    os.makedirs(repo_dir, exist_ok=True)
    try:
        Repo.clone_from(repo['url'], repo_dir)
    except Exception as e:
        print(f"Không thể clone {repo['url']}: {e}")
        return None

    # Lấy danh sách các file .py hoặc .java
    file_list = []
    for root, dirs, files in os.walk(repo_dir):
        for file in files:
            if file.endswith('.py') or file.endswith('.java'):
                relative_path = os.path.relpath(os.path.join(root, file), repo_dir)
                file_list.append(relative_path)

    return {
        "name": f"project_{index}",
        "language": repo['language'],
        "url": repo['url'],
        "files": file_list
    }

# === MAIN PIPELINE FUNCTION ===
def crawl_data_from_github(queries, max_repos_per_query=1):
    os.makedirs(RAW_CODE_DIR, exist_ok=True)
    all_repos = []

    for query in queries:
        repos = search_github_repos(query, max_repos_per_query)
        all_repos.extend(repos)

    project_metadata = []
    for idx, repo in enumerate(tqdm(all_repos, desc="Cloning repositories")):
        meta = clone_repo(repo, idx + 1)
        if meta:
            project_metadata.append(meta)

    # Lưu metadata
    os.makedirs(os.path.dirname(METADATA_FILE), exist_ok=True)
    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(project_metadata, f, indent=2, ensure_ascii=False)

    print(f"✅ Đã lưu thông tin vào {METADATA_FILE}")
