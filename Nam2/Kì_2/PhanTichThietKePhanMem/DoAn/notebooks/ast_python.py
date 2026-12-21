import ast
import matplotlib.pyplot as plt
import networkx as nx

# Example Python code
source_code = """
def add(x, y):
    return x + y

result = add(10, 5)
print(result)
"""

# Parse the source code into an AST
parsed_ast = ast.parse(source_code)

# Function to recursively add nodes to graph
def add_nodes_edges(graph, node, parent=None):
    node_label = type(node).__name__
    node_id = id(node)
    graph.add_node(node_id, label=node_label)

    if parent is not None:
        graph.add_edge(parent, node_id)

    for child in ast.iter_child_nodes(node):
        add_nodes_edges(graph, child, node_id)

# Create and populate the graph
graph = nx.DiGraph()
add_nodes_edges(graph, parsed_ast)

# Visualization of AST using NetworkX
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(graph)
labels = nx.get_node_attributes(graph, 'label')
nx.draw(graph, pos, labels=labels, with_labels=True, arrows=True, node_size=2000, node_color='lightblue', font_size=10, font_weight='bold')
plt.title("Visualization of Python AST")
plt.show()
