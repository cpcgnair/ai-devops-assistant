# Architecture

```text
User
  |
  v
Python Agent (Ollama tool-calling loop)
  |-------------------------------|
  v                               v
RAG tool                          MCP client
  |                               |
Ollama embedding model            STDIO MCP protocol
  |                               |
Chroma PersistentClient           Read-only Kubernetes MCP server
  |                               |
Markdown runbooks                 Kubernetes Python client / kubeconfig
```

## Responsibilities

- **LLM:** interprets the request, selects tools, and writes the final explanation.
- **Agent:** runs the tool-calling loop and enforces a maximum number of steps.
- **RAG:** retrieves locally approved runbook chunks relevant to the question.
- **Embedding model:** maps runbook chunks and questions into vectors.
- **Chroma:** stores vectors, text, and source metadata locally.
- **MCP client/server:** standardizes tool discovery and invocation.
- **Kubernetes API client:** performs only read operations in this example.

## Request example

1. User asks: `Why is curl-test failing?`
2. Agent calls `list_pods` or `describe_pod` through MCP.
3. Agent calls `get_pod_logs` through MCP.
4. Agent calls `search_runbooks` through RAG.
5. LLM correlates live evidence with approved guidance.
6. Final response separates evidence, likely cause, and recommended commands.
