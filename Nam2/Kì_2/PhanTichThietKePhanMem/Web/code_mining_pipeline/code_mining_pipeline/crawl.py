import os
import json
import requests
from git import Repo
from tqdm import tqdm
from dotenv import load_dotenv
import click

# Load environment variables
load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

# Default directories and metadata file
DEFAULT_RAW_DIR = 'data/raw_code'
DEFAULT_METADATA_FILE = 'data/project_list.json'

# Logger
from .utils.logging import get_logger
log = get_logger(__name__)


def search_github_repos(query: str, max_results: int = 5) -> list:
    """
    Search GitHub repositories by query and return a list of metadata dicts.
    """
    url = "https://api.github.com/search/repositories"
    params = {"q": query, "per_page": max_results}
    log.info("Searching GitHub: q=%s, per_page=%d", query, max_results)
    try:
        resp = requests.get(url, headers=HEADERS, params=params, timeout=10)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        log.error("GitHub API request failed: %s", e)
        return []
    data = resp.json()
    repos = []
    for item in data.get("items", []):
        repos.append({
            "name": item.get("name"),
            "url": item.get("clone_url"),
            "language": (item.get("language") or "unknown").lower()
        })
    log.info("Found %d repositories", len(repos))
    return repos


def clone_repo(repo: dict, index: int, out_dir: str) -> dict:
    """
    Clone a repository and return its metadata (including file list)."""
    repo_dir = os.path.join(out_dir, f"{repo['name']}_{index}")
    os.makedirs(repo_dir, exist_ok=True)
    log.info("Cloning %s into %s", repo['url'], repo_dir)
    try:
        Repo.clone_from(repo['url'], repo_dir)
    except Exception as e:
        log.error("Failed to clone %s: %s", repo['url'], e)
        return None

    # Collect Python and Java files
    file_list = []
    for root, _, files in os.walk(repo_dir):
        for fname in files:
            if fname.endswith(('.py', '.java')):
                rel = os.path.relpath(os.path.join(root, fname), repo_dir)
                file_list.append(rel)

    return {
        "name": f"project_{index}",
        "url": repo['url'],
        "language": repo['language'],
        "files": file_list
    }


def search_and_clone(query: str,
                     out_dir: str = DEFAULT_RAW_DIR,
                     max_results: int = 5,
                     metadata_file: str = DEFAULT_METADATA_FILE) -> None:
    """
    High-level function: search repos by query, clone them, and write metadata to JSON.
    """
    os.makedirs(out_dir, exist_ok=True)
    repos = search_github_repos(query, max_results)
    if not repos:
        log.warning("No repositories found for query '%s'", query)
    metadata = []
    for idx, repo in enumerate(tqdm(repos, desc="Cloning repositories"), start=1):
        meta = clone_repo(repo, idx, out_dir)
        if meta:
            metadata.append(meta)

    os.makedirs(os.path.dirname(metadata_file), exist_ok=True)
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    log.info("Saved metadata (%d entries) to %s", len(metadata), metadata_file)


@click.command()
@click.option('--query', '-q', required=True, help='GitHub search query string')
@click.option('--max', '-m', 'max_results', default=5, show_default=True,
              help='Maximum number of repositories to clone')
@click.option('--out', '-o', 'out_dir', default=DEFAULT_RAW_DIR, show_default=True,
              help='Directory to store cloned repositories')
@click.option('--metadata', '-M', 'metadata_file', default=DEFAULT_METADATA_FILE, show_default=True,
              help='Path to JSON file for saving metadata')
def main(query: str, max_results: int, out_dir: str, metadata_file: str):
    """
    Crawl GitHub repositories matching a query, clone code, and save metadata.
    """
    search_and_clone(query, out_dir, max_results, metadata_file)


if __name__ == '__main__':
    main()
