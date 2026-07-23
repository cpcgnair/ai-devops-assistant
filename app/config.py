from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    chat_model: str = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
    embed_model: str = os.getenv("OLLAMA_EMBED_MODEL", "embeddinggemma")
    chroma_path: Path = Path(os.getenv("CHROMA_PATH", "./chroma_db"))
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "devops_runbooks")
    knowledge_dir: Path = Path(os.getenv("KNOWLEDGE_DIR", "./knowledge"))
    kube_context: str | None = os.getenv("KUBE_CONTEXT") or None
    kube_mock: bool = _bool("KUBE_MOCK", True)
    mcp_server_command: str = os.getenv("MCP_SERVER_COMMAND", "python")
    mcp_server_args: tuple[str, ...] = tuple(
        part for part in os.getenv("MCP_SERVER_ARGS", "-m,mcp_server.kubernetes_server").split(",") if part
    )
    max_agent_steps: int = int(os.getenv("MAX_AGENT_STEPS", "8"))


settings = Settings()
