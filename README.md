# AI DevOps Assistant: Agent + RAG + MCP + Ollama

A small public-friendly learning project that combines:

- a local **Llama LLM** through Ollama;
- **RAG** over Kubernetes runbooks using Ollama embeddings and Chroma;
- an **AI agent** that selects tools and correlates evidence;
- a read-only **Kubernetes MCP server**;
- mock mode so the complete project works without a cluster;
- MCP Inspector testing through `npx`.

> This is an educational reference implementation, not a production autonomous operator.

## Architecture

```text
Question -> Ollama agent
              |-- search_runbooks -> Ollama embeddings -> Chroma -> Markdown runbooks
              |-- MCP client -> STDIO -> Kubernetes MCP server -> Kubernetes API
              `-- final evidence-based answer
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

ollama pull llama3.2
ollama pull embeddinggemma
python -m scripts.ingest

KUBE_MOCK=true python -m scripts.test_mcp_client
KUBE_MOCK=true python -m app.agent
```

Ask:

```text
Check curl-test in the default namespace and explain why it is restarting.
```

## Test the MCP server with Inspector (`npx`)

```bash
KUBE_MOCK=true npx -y @modelcontextprotocol/inspector \
  python -m mcp_server.kubernetes_server
```

Open **Tools**, then test `server_info`, `list_pods`, `describe_pod`, and `get_pod_logs`.

## Live Kubernetes mode

```bash
kubectl get pods -A
export KUBE_MOCK=false
export KUBE_CONTEXT="$(kubectl config current-context)"
python -m app.agent
```

The server only exposes read operations. Review [Security](docs/SECURITY.md) before connecting it to a real environment.

## Documentation

- [Complete setup: Llama, embeddings, Chroma, MCP Inspector](docs/SETUP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Testing and troubleshooting](docs/TESTING.md)
- [Security](docs/SECURITY.md)
- [Publishing to GitLab](docs/GITLAB.md)

## Project structure

```text
ai-devops-assistant/
├── app/                     # Agent, RAG, MCP client, configuration
├── mcp_server/              # Read-only Kubernetes MCP server
├── knowledge/               # Public sample runbooks
├── scripts/                 # Ingestion and component tests
├── docs/                    # Setup, architecture, testing, security
├── tests/                   # Unit tests
├── .env.example
├── .gitlab-ci.yml
├── requirements.txt
└── README.md
```

## Safety design

- Mock mode is enabled by default.
- No delete, restart, scale, patch, apply, or other mutation tool exists.
- Tool output is treated as evidence, not as permission to act.
- Secrets, kubeconfigs, local vector data, and `.env` are ignored.

## License

MIT
