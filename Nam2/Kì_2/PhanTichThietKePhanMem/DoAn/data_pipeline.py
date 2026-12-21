from src.ast_parser.parser import ASTProcessor
from src.ast_parser.extractor import ASTFeatureExtractor
from src.ast_parser.crawl_data import crawl_data_from_github
from src.uml_generator import generate_class_diagram, generate_sequence_diagram
from transformers import AutoTokenizer
import json


if __name__ == "__main__":

    # queries = "RAG_film_chatbot"
    # crawl_data_from_github(queries, max_repos_per_query=1)

    # input_dir = "data/raw_code"
    # output_dir = "data/parsed_ast"

    # processor = ASTProcessor(input_dir, output_dir)
    # processor.process_files()   

    ast_input = "data/parsed_ast"
    output_dir = "data/extracted"
    extractor = ASTFeatureExtractor(ast_input, output_dir)
    extractor.extract_from_all_projects()

    extracted_json = "data/extracted"
    for json_file in os.listdir(extracted_json):
        json_path = json_file
        output_path = json_file.replace("parsed_ast", "uml")
        print(f"Processing {json_path}...")

        # generate_class_diagram(json_path, output_path)
        # generate_sequence_diagram(json_path, output_path.replace(".puml", "_sequence.puml"))
        print(f"Generated UML diagrams for {json_path} and saved to {output_path}")





