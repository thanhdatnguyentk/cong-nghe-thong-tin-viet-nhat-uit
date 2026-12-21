import tree_sitter_python as tspython
from tree_sitter import Language, Parser

PY_LANGUAGE = Language(tspython.language())

parser = Parser(PY_LANGUAGE)

tree = parser.parse(
    bytes(
        """
def add(x, y):
    return x + y

result = add(10, 5)
print(result)
""",
        "utf8"
    )
)

code = b'def add(x, y): return x + y'
tree = parser.parse(code)

cursor = tree.walk()

def print_cursor(cursor, indent=0):
    while True:
        node = cursor.node
        print(' ' * indent + f'{node.type}: {node.text.decode("utf-8")}')
        if cursor.goto_first_child():
            print_cursor(cursor, indent + 2)
            cursor.goto_parent()
        if not cursor.goto_next_sibling():
            break

print_cursor(cursor)