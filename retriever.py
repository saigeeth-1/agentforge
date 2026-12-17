"""Graph-based code retrieval: functions are nodes, calls are edges."""
import ast
import re
from pathlib import Path

import networkx as nx

KNOWLEDGE = Path(__file__).parent / "knowledge"


def words(text):
    return set(re.findall(r"[a-z]+", text.lower().replace("_", " ")))


def build_graph(folder=KNOWLEDGE):
    graph = nx.DiGraph()
    for path in Path(folder).rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef):
                calls = {c.func.id for c in ast.walk(node)
                         if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
                graph.add_node(node.name, code=ast.get_source_segment(source, node), calls=calls)
    for name, data in list(graph.nodes(data=True)):
        graph.add_edges_from((name, c) for c in data["calls"] if c in graph)
    return graph


def search(query, top_k=2):
    """Return the best keyword matches plus the functions they call."""
    graph = build_graph()
    wanted = words(query)
    scored = [(len(wanted & words(n + " " + (ast.get_docstring(ast.parse(d["code"]).body[0]) or ""))), n)
              for n, d in graph.nodes(data=True)]
    hits = [n for score, n in sorted(scored, reverse=True)[:top_k] if score > 0]
    names = list(dict.fromkeys(hits + [c for h in hits for c in graph.successors(h)]))
    return "\n\n".join(graph.nodes[n]["code"] for n in names)
