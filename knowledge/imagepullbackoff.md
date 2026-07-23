# ImagePullBackOff Runbook

## Meaning
The kubelet cannot pull a container image and is backing off before retrying.

## Investigation

```bash
kubectl describe pod POD -n NAMESPACE
kubectl get pod POD -n NAMESPACE -o jsonpath='{.spec.containers[*].image}'
kubectl get secret -n NAMESPACE
```

## Common causes
- Image repository or tag is wrong.
- Registry credentials are missing or expired.
- `imagePullSecrets` references the wrong Secret.
- Node cannot reach the registry.
- Registry rate limit or outage.

The Events section normally contains the most useful pull error.
