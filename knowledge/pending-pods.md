# Pending Pod Runbook

A Pending pod has been accepted by Kubernetes but has not started. Inspect scheduling events first.

```bash
kubectl describe pod POD -n NAMESPACE
kubectl get events -n NAMESPACE --sort-by=.lastTimestamp
kubectl get nodes
kubectl describe node NODE
kubectl get pvc -n NAMESPACE
```

Common evidence includes insufficient CPU/memory, untolerated taints, node selector mismatch, unbound PVCs, or topology constraints.
