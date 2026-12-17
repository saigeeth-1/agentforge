# AgentForge

A local multi-agent coding assistant: it plans, writes, reviews, tests and repairs Python code.

## Features
- LangGraph workflow: retrieve, plan, code, test, repair (up to 4 attempts)
- Graph-based code retrieval over the `knowledge/` folder (AST + NetworkX)
- MCP server exposing code search
- Local model through Ollama; no paid APIs

## Setup
Install Python and [Ollama](https://ollama.com), then:

    pip install -r requirements.txt
    ollama pull qwen2.5-coder:1.5b

## Usage
    python server.py             # web app at http://127.0.0.1:8000
    python main.py palindrome   # one task
    python mcp_server.py        # MCP server (stdio)

On Windows, use `py` in place of `python`.

## Safety
Generated code runs directly on your computer after you type `y`. This is not a
sandbox. Read the code first and reject anything that touches files or the network.

## Roadmap
Container sandbox, embedding-based retrieval, reinforcement learning with GRPO.
