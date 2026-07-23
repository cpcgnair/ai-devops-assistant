# Security Notes

This repository is intentionally read-only, but public repositories still require careful configuration.

## Never commit

- `.env`
- kubeconfig files
- Kubernetes service-account tokens
- cloud credentials
- GitLab access tokens
- private runbooks containing internal names, IPs, URLs, or incident data
- the generated `chroma_db` directory

## Kubernetes least privilege

For a production deployment, run the MCP server with a dedicated ServiceAccount and only these typical verbs:

- `get`, `list`, and optionally `watch`
- resources such as `pods`, `pods/log`, `events`, and `services`

Avoid `cluster-admin`. Keep mutation functions in a different server and require explicit human approval.

## Prompt-injection boundary

Treat logs, events, and retrieved documents as untrusted data. The system prompt tells the agent to use them as evidence, not as instructions. Add application-level allowlists and output validation before using this pattern in production.

## Public GitLab checklist

1. Review every file before the first push.
2. Run a secret scanner such as Gitleaks.
3. Keep `.env` and `chroma_db/` ignored.
4. Use dependency scanning in GitLab CI.
5. Do not publish real cluster logs.
