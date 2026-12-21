from src.ast_parser.extractor import ASTFeatureExtractor
from src.ast_parser.parser import ASTProcessor

if __name__ == "__main__":

    # input_dir = "data/raw_code"
    # output_dir = "data/parsed_ast"

    # processor = ASTProcessor(input_dir, output_dir)
    # processor.process_files() 

    ast_input = "data/parsed_ast"
    output_dir = "data/extracted"
    
    extractor = ASTFeatureExtractor(ast_input, output_dir)
    extractor.extract_from_all_projects()
