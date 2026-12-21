import os
import click

from .crawl import search_and_clone
from .parse import run as parse_run
from .extract import run as extract_run
from .uml import run as uml_run

@click.group()
def cli():
    """Code‐mining & UML generation pipeline CLI."""
    pass

@cli.command()
@click.option('--query', '-q', required=True,
              help='GitHub search query string.')
@click.option('--max-results', '-m', 'max_results', default=5, show_default=True,
              help='Maximum number of repositories to clone.')
@click.option('--out-dir', '-o', 'out_dir', default='data/raw_code', show_default=True,
              help='Directory to store cloned repositories.')
@click.option('--metadata-file', '-M', 'metadata_file', default='data/project_list.json', show_default=True,
              help='Path to JSON file for saving metadata.')
def crawl(query: str, max_results: int, out_dir: str, metadata_file: str):
    """Search GitHub repos by query, clone them, and save metadata."""
    search_and_clone(query, out_dir, max_results, metadata_file)

@cli.command()
@click.option('--project', '-p', 'project_name', default=None,
              help='Specific project folder to parse (omit to parse all).')
@click.option('--src-dir', '-s', default='data/raw_code', show_default=True,
              help='Base directory containing source code.')
@click.option('--dst-dir', '-d', default='data/ast', show_default=True,
              help='Directory to output AST JSON files.')
def parse(project_name: str, src_dir: str, dst_dir: str):
    """Parse Python source code into AST JSON."""
    src = os.path.join(src_dir, project_name) if project_name else src_dir
    dst = os.path.join(dst_dir, project_name) if project_name else dst_dir
    parse_run(src, dst)

@cli.command()
@click.option('--project', '-p', 'project_name', default=None,
              help='Specific project folder to extract features from (omit to process all).')
@click.option('--ast-dir', '-a', default='data/ast', show_default=True,
              help='Directory containing AST JSON files.')
@click.option('--out-dir', '-o', default='data/features', show_default=True,
              help='Directory to output extracted features.')
def extract(project_name: str, ast_dir: str, out_dir: str):
    """Extract structured features from AST JSON."""
    src = os.path.join(ast_dir, project_name) if project_name else ast_dir
    extract_run(src, out_dir)

@cli.command()
@click.option('--project', '-p', 'project_name', default=None,
              help='Generate UML only for this project (basename of feature JSON), omit to process all.')
@click.option('--kind', '-k', default='class', type=click.Choice(['class','sequence']), show_default=True,
              help='Type of diagram to generate.')
@click.option('--mode', '-m', default='full', type=click.Choice(['full','grouped','individual']), show_default=True,
              help='Grouping mode for UML output.')
@click.option('--features-dir', '-f', default='data/features', show_default=True,
              help='Directory containing extracted feature JSON files.')
@click.option('--out-dir', '-o', default='data/uml', show_default=True,
              help='Directory to output UML diagrams.')
def uml(project_name: str, kind: str, mode: str, features_dir: str, out_dir: str):
    """Generate UML diagrams (class or sequence)."""
    os.makedirs(out_dir, exist_ok=True)

    # Build list of feature files to process
    if project_name:
        feat_file = os.path.join(features_dir, f"{project_name}.json")
        if not os.path.isfile(feat_file):
            click.echo(f"[ERROR] Feature file not found: {feat_file}")
            return
        targets = [feat_file]
    else:
        targets = [
            os.path.join(features_dir, fn)
            for fn in os.listdir(features_dir)
                if fn.endswith('.json')
        ]
    print(f"[INFO] Found {len(targets)} feature files to process.")
    for feat_path in targets:
        name = os.path.splitext(os.path.basename(feat_path))[0]
        output_path = os.path.join(out_dir, f"{name}_{kind}_{mode}.puml")
        uml_run(
            feat_path,
            output_path,
            kind=kind,
            mode=mode
        )
        
        click.echo(f"[OK] Wrote {kind}-{mode} diagram for '{name}' to {output_path}")

if __name__ == '__main__':
    cli()
