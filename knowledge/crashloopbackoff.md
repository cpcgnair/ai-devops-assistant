# CrashLoopBackOff Runbook

## Meaning
A container starts, exits, and Kubernetes repeatedly attempts to restart it. CrashLoopBackOff is a restart backoff condition, not the original error.

## Read-only investigation

```bash
kubectl get pod POD -n NAMESPACE
kubectl describe pod POD -n NAMESPACE
kubectl logs POD -n NAMESPACE --tail=100
kubectl logs POD -n NAMESPACE --previous --tail=100
kubectl get events -n NAMESPACE --sort-by=.lastTimestamp
```

## Common causes
- Application exits because configuration or an environment variable is missing.
- Invalid command, arguments, or entrypoint.
- Dependency DNS/network failure.
- Permission or filesystem error.
- Liveness probe repeatedly kills the container.
- Resource limit causes OOMKilled.

## Evidence rules
Use `lastState.terminated.reason`, exit code, events, and current/previous logs. Do not conclude a root cause from CrashLoopBackOff alone.
