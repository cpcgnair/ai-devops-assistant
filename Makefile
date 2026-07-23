.PHONY: setup models ingest rag-test mcp-test agent test clean

setup:
	python3 -m venv .venv
	. .venv/bin/activate && python -m pip install --upgrade pip && pip install -r requirements.txt

models:
	ollama pull llama3.2
	ollama pull embeddinggemma

ingest:
	python -m scripts.ingest

rag-test:
	python -m scripts.test_rag "Why is a pod restarting continuously?"

mcp-test:
	KUBE_MOCK=true npx -y @modelcontextprotocol/inspector python -m mcp_server.kubernetes_server

agent:
	python -m app.agent

test:
	pytest -q

clean:
	rm -rf chroma_db .pytest_cache __pycache__ app/__pycache__ mcp_server/__pycache__ scripts/__pycache__ tests/__pycache__
