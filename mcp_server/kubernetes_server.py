from __future__ import annotations

import json
import os
from typing import Any

from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("read-only-kubernetes")
MOCK = os.getenv("KUBE_MOCK", "true").lower() in {"1", "true", "yes", "on"}
KUBE_CONTEXT = os.getenv("KUBE_CONTEXT") or None
_core_api: client.CoreV1Api | None = None


def core_api() -> client.CoreV1Api:
    global _core_api
    if _core_api is None:
        try:
            config.load_kube_config(context=KUBE_CONTEXT)
        except config.ConfigException:
            config.load_incluster_config()
        _core_api = client.CoreV1Api()
    return _core_api


def _error(action: str, exc: Exception) -> str:
    return json.dumps({"ok": False, "action": action, "error": str(exc)}, indent=2)


@mcp.tool()
def server_info() -> str:
    """Return server mode and safety information. This tool never contacts Kubernetes."""
    return json.dumps({
        "name": "read-only-kubernetes",
        "mode": "mock" if MOCK else "live",
        "write_operations": False,
        "context": KUBE_CONTEXT,
    }, indent=2)


@mcp.tool()
def list_pods(namespace: str = "default") -> str:
    """List pods in a namespace with phase, readiness, restart count, and image."""
    if MOCK:
        return json.dumps({"namespace": namespace, "pods": [
            {"name": "curl-test", "phase": "CrashLoopBackOff", "ready": False, "restarts": 7, "image": "curlimages/curl:8.10.1"},
            {"name": "nginx-demo", "phase": "Running", "ready": True, "restarts": 0, "image": "nginx:1.27"},
        ]}, indent=2)
    try:
        pods = core_api().list_namespaced_pod(namespace=namespace).items
        output: list[dict[str, Any]] = []
        for pod in pods:
            statuses = pod.status.container_statuses or []
            output.append({
                "name": pod.metadata.name,
                "phase": pod.status.phase,
                "ready": all(s.ready for s in statuses) if statuses else False,
                "restarts": sum(s.restart_count for s in statuses),
                "images": [s.image for s in statuses],
            })
        return json.dumps({"namespace": namespace, "pods": output}, indent=2)
    except (ApiException, config.ConfigException, OSError) as exc:
        return _error("list_pods", exc)


@mcp.tool()
def describe_pod(pod_name: str, namespace: str = "default") -> str:
    """Read pod status, container states, conditions, and recent warning events."""
    if MOCK:
        return json.dumps({
            "name": pod_name,
            "namespace": namespace,
            "phase": "Running",
            "containers": [{
                "name": "curl-test", "ready": False, "restart_count": 7,
                "state": {"waiting": {"reason": "CrashLoopBackOff"}},
                "last_state": {"terminated": {"exit_code": 6, "reason": "Error"}},
            }],
            "warning_events": ["Back-off restarting failed container curl-test"],
        }, indent=2)
    try:
        api = core_api()
        pod = api.read_namespaced_pod(name=pod_name, namespace=namespace)
        events = api.list_namespaced_event(
            namespace=namespace,
            field_selector=f"involvedObject.name={pod_name},involvedObject.kind=Pod",
        ).items
        statuses = []
        for s in pod.status.container_statuses or []:
            statuses.append({
                "name": s.name,
                "ready": s.ready,
                "restart_count": s.restart_count,
                "state": s.state.to_dict() if s.state else None,
                "last_state": s.last_state.to_dict() if s.last_state else None,
            })
        payload = {
            "name": pod.metadata.name,
            "namespace": pod.metadata.namespace,
            "phase": pod.status.phase,
            "node": pod.spec.node_name,
            "containers": statuses,
            "conditions": [c.to_dict() for c in (pod.status.conditions or [])],
            "warning_events": [e.message for e in events if e.type == "Warning"][-10:],
        }
        return json.dumps(payload, default=str, indent=2)
    except (ApiException, config.ConfigException, OSError) as exc:
        return _error("describe_pod", exc)


@mcp.tool()
def get_pod_logs(
    pod_name: str,
    namespace: str = "default",
    container: str | None = None,
    tail_lines: int = 100,
    previous: bool = False,
) -> str:
    """Get recent pod logs. Set previous=true for the prior crashed container instance."""
    tail_lines = max(1, min(tail_lines, 500))
    if MOCK:
        return "curl: (6) Could not resolve host: backend.default.svc.cluster.local"
    try:
        return core_api().read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            container=container,
            tail_lines=tail_lines,
            previous=previous,
            timestamps=True,
        )
    except (ApiException, config.ConfigException, OSError) as exc:
        return _error("get_pod_logs", exc)


if __name__ == "__main__":
    # STDIO is intentional. Do not print normal logs to stdout because stdout carries MCP messages.
    mcp.run(transport="stdio")
