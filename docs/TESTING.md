# Testing and Troubleshooting

## Fast verification sequence

```bash
source .venv/bin/activate
ollama list
curl http://localhost:11434/api/tags
python -m scripts.ingest
python -m scripts.test_rag "ImagePullBackOff"
KUBE_MOCK=true python -m scripts.test_mcp_client
KUBE_MOCK=true python -m app.agent
pytest -q
```

## MCP Inspector command

```bash
KUBE_MOCK=true npx -y @modelcontextprotocol/inspector \
  python -m mcp_server.kubernetes_server
```

## Common issues

### `Connection refused` on port 11434
Ollama is not running. Start it with `ollama serve` or open the Ollama desktop application.

### `model not found`
Pull the model names configured in `.env`:

```bash
ollama pull llama3.2
ollama pull embeddinggemma
```

### RAG returns no documents
Run `python -m scripts.ingest`. Confirm `knowledge/*.md` exists and `CHROMA_PATH` is writable.

### MCP server appears to hang
A STDIO MCP server waits for a client. Test it through `scripts.test_mcp_client` or MCP Inspector.

### Inspector cannot start Python
Activate `.venv` first, or pass the full interpreter path:

```bash
npx -y @modelcontextprotocol/inspector \
  "$PWD/.venv/bin/python" -m mcp_server.kubernetes_server
```

### Live Kubernetes mode fails
Confirm the selected kubeconfig context works with `kubectl`. Set `KUBE_CONTEXT` explicitly. The Python Kubernetes package reads the same kubeconfig by default.

### Agent loops or gives a weak answer
Use a model with reliable tool calling, verify the MCP tools independently, and increase `MAX_AGENT_STEPS` only after checking why the model repeats calls.
