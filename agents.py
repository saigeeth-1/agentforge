"""Multi-agent workflow: retrieve -> plan -> code -> test -> repair."""
import ast
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

import llm
import retriever
import runner

MAX_ATTEMPTS = 4


class State(TypedDict, total=False):
    task: str
    tests: str
    context: str
    plan: str
    code: str
    feedback: str
    attempts: int
    passed: bool
    stopped: bool
    review: str
    model: str


def retrieve(state):
    return {"context": retriever.search(state["task"])}


def plan(state):
    return {"plan": llm.ask("You are a planner. Give at most 5 short steps, including edge cases. No code.",
                            state["task"], model=state.get("model"))}


def write_tests(state):
    answer = llm.ask("Write 3 to 5 plain assert statements that test the task. Call the functions "
                     "directly, with no imports of the solution. Reply with one code block.",
                     state["task"], model=state.get("model"))
    return llm.extract_code(answer)


def add_missing(code):
    """Copy in any knowledge-folder function that is called but never defined."""
    graph = retriever.build_graph()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code
    defined = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    used = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name)]
    for name in dict.fromkeys(used):
        if name in graph and name not in defined:
            code = graph.nodes[name]["code"] + "\n\n" + code
    return code


def code(state):
    prompt = f"Task: {state['task']}\n\nPlan:\n{state['plan']}\n\nThe code must pass:\n{state['tests']}"
    if state.get("context"):
        prompt += f"\n\nRelated code you may copy from:\n{state['context']}"
    if state.get("feedback"):
        prompt += (f"\n\nPrevious code:\n{state['code']}\n\nError:\n{state['feedback']}"
                   f"\n\nReviewer:\n{state.get('review', '')}")
    system = ("You are a Python programmer. Reply with one complete code block. Define or import "
              "everything you use. Handle edge cases. No input() calls. Do not include the tests.")
    for temperature in (0.2, 0.8):  # retry hotter if the code is broken or unchanged
        new = add_missing(llm.extract_code(llm.ask(system, prompt, temperature, state.get("model"))))
        try:
            ast.parse(new)
        except SyntaxError:
            continue
        if new != state.get("code"):
            break
    return {"code": new, "attempts": state.get("attempts", 0) + 1}


def review(state):
    return {"review": llm.ask("You are a code reviewer. In 2 sentences, name the faulty line and the fix.",
                              f"Code:\n{state['code']}\n\nError:\n{state['feedback']}",
                              model=state.get("model"))}


def test(state):
    if not runner.approve(state["code"]):
        return {"passed": False, "stopped": True, "feedback": "Not approved."}
    passed, output = runner.run_tests(state["code"], state["tests"])
    print("PASSED" if passed else f"FAILED\n{output}")
    return {"passed": passed, "feedback": output}


def next_step(state):
    done = state["passed"] or state.get("stopped") or state["attempts"] >= MAX_ATTEMPTS
    return END if done else "review"


def build():
    graph = StateGraph(State)
    for name, node in [("retrieve", retrieve), ("plan", plan), ("code", code), ("test", test), ("review", review)]:
        graph.add_node(name if name != "plan" else "planner", node)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "planner")
    graph.add_edge("planner", "code")
    graph.add_edge("code", "test")
    graph.add_edge("review", "code")
    graph.add_conditional_edges("test", next_step, ["review", END])
    return graph.compile()
