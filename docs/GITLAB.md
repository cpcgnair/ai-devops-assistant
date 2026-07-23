# Publish to a Public GitLab Repository

## Create and push

Create an empty GitLab project, then run:

```bash
git init
git branch -M main
git add .
git status
git commit -m "Initial open-source AI DevOps assistant"
git remote add origin YOUR_GITLAB_REPOSITORY_URL
git push -u origin main
```

## Before pushing

```bash
cp .env.example .env
# Test locally, but do not add .env.
git status --ignored
```

Confirm that `.env`, `.venv/`, `chroma_db/`, kubeconfigs, and credentials are not staged.

## Suggested project description

> A local, open-source AI DevOps assistant demonstrating Ollama LLM tool calling, Chroma-based RAG, and a read-only Kubernetes MCP server with mock and live modes.

## Suggested GitLab topics

`ai`, `devops`, `kubernetes`, `mcp`, `rag`, `ollama`, `chroma`, `llm`, `python`
