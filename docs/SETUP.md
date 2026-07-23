# Setup Guide

## Prerequisites

- macOS, Linux, or Windows with WSL
- Python 3.11 or 3.12
- Node.js 20+ and `npx` for MCP Inspector
- Ollama
- Optional: `kubectl` and a reachable Kubernetes cluster

## 1. Clone and create a virtual environment

```bash
git clone YOUR_GITLAB_REPOSITORY_URL
cd ai-devops-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell activation:

```powershell
.venv\Scripts\Activate.ps1
```

## 2. Install and start Ollama

macOS with Homebrew:

```bash
brew install ollama
ollama serve
```

Alternatively, install Ollama from its official installer. Keep `ollama serve` running in a terminal when the desktop application does not start the service automatically.

Verify the API:

```bash
curl http://localhost:11434/api/tags
```

## 3. Pull the Llama chat model

```bash
ollama pull llama3.2
ollama run llama3.2 "Explain Kubernetes in one sentence"
```

For more capable hardware, set another tool-capable model in `.env`, such as a larger Llama or Qwen model available in your Ollama installation.

## 4. Pull and test the embedding model

```bash
ollama pull embeddinggemma
curl http://localhost:11434/api/embed \
  -H 'Content-Type: application/json' \
  -d '{"model":"embeddinggemma","input":"CrashLoopBackOff troubleshooting"}'
```

The response contains a numeric vector. Always use the same embedding model for ingestion and querying.

## 5. Chroma setup

No separate Chroma server is required for this demo. Python uses `chromadb.PersistentClient`, and files are saved under `./chroma_db`.

Index the sample runbooks:

```bash
python -m scripts.ingest
```

Test retrieval:

```bash
python -m scripts.test_rag "pod restarts and cannot resolve a service name"
```

To rebuild the local index:

```bash
rm -rf chroma_db
python -m scripts.ingest
```

## 6. Test MCP without Kubernetes

The repository defaults to safe mock mode:

```bash
export KUBE_MOCK=true
python -m scripts.test_mcp_client
```

You should see the discovered tools and a `server_info` result.

## 7. Test MCP with `npx` MCP Inspector

From the repository root with the virtual environment active:

```bash
KUBE_MOCK=true npx -y @modelcontextprotocol/inspector \
  python -m mcp_server.kubernetes_server
```

The Inspector normally opens its UI in a browser. In the **Tools** tab:

1. Run `server_info` with `{}`.
2. Run `list_pods` with `{"namespace":"default"}`.
3. Run `describe_pod` with `{"pod_name":"curl-test","namespace":"default"}`.
4. Run `get_pod_logs` with `{"pod_name":"curl-test","namespace":"default","previous":true}`.

Do not run the STDIO server alone and expect a normal prompt. It waits for an MCP client and uses stdout for protocol messages.

## 8. Run the complete agent in mock mode

```bash
KUBE_MOCK=true python -m app.agent
```

Example question:

```text
Check curl-test in the default namespace and explain why it is restarting.
```

## 9. Connect to a real cluster

First verify your normal Kubernetes access:

```bash
kubectl config current-context
kubectl get pods -A
```

Then edit `.env`:

```dotenv
KUBE_MOCK=false
KUBE_CONTEXT=your-context-name
```

Run read-only tests:

```bash
python -m scripts.test_mcp_client
npx -y @modelcontextprotocol/inspector python -m mcp_server.kubernetes_server
python -m app.agent
```

The current MCP server exposes no mutation tools.
