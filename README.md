# SignalOps AI

**Intelligent diagnostics. Reliable networks.**

A local learning prototype for synthetic telecom incident triage, evidence retrieval and human-reviewed recommendations. Not affiliated with a telecom provider. No live network diagnostics or automatic remediation.

## Architecture

```mermaid
flowchart TD
  UI[Web dashboard] --> API[FastAPI / Pydantic]
  API --> T[LangGraph: triage]
  T --> R[Category-filtered retrieval]
  R <--> C[ChromaDB]
  R <--> E[Ollama embeddings]
  R --> D[Simulated diagnostics]
  D --> V[LLM evidence ID selection and validation]
  V <--> L[Ollama local LLM]
  V --> S[SQLite incident history]
  API --> S
  S --> H[Local human review]
```

The classifier uses TF-IDF and logistic regression trained on 30 synthetic examples. The agent uses nomic-embed-text embeddings and llama3.2:3b. Python maps validated evidence IDs to generic knowledge procedures. The separate Analyze incident route uses TF-IDF retrieval; the Local AI draft route is unverified. The graph is sequential, not autonomous model-driven tool calling.

## Local setup

Install Python 3.12 and Ollama. In PowerShell from the repository root:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8001
```

Open http://localhost:8001/ and http://localhost:8001/docs. Use synthetic examples only.

## Docker Desktop

Start Docker Desktop and host Ollama. Stop any local Uvicorn instance using port 8001.

```powershell
docker compose up --build -d
docker compose ps
```

The dashboard is bound to localhost:8001. The named volume stores SQLite and ChromaDB data. `docker compose down` retains the volume; do not use `-v` unless intentionally deleting demo data.

## Local Kubernetes

Enable Docker Desktop Kubernetes. Confirm the current context is the intended local cluster. With the Compose image built:

```powershell
kubectl config current-context
docker tag signalops_ai_v4-api:latest signalops:local
kubectl apply -f deployment.yaml
kubectl rollout status deployment/signalops
kubectl port-forward service/signalops 8002:8001
```

If the Compose image has a different name, use `docker build -t signalops:local .` instead. Open http://localhost:8002/. Kubernetes uses a separate 1 GiB PVC. The manifest uses one replica, non-root execution and a ClusterIP service. Local image availability and host Ollama networking depend on the runtime.

## Validation status

Manual local Python, Docker and Kubernetes investigations were performed during development, including the same synthetic satellite scenario. Incident history was retrieved after container/pod recreation; the satellite knowledge document and 768-dimensional embedding were accessible afterward. These are smoke checks, not comprehensive reliability or accuracy evaluations. The GitHub Actions workflow is configured to run Pytest and build an image on pushes and pull requests; remote execution and the final test suite have not been verified for this release. No new application tests were run during packaging.

## Privacy and limitations

- Use synthetic data only. Inputs are stored without automatic redaction; no authentication or authorization is implemented. Do not expose the app or Ollama publicly.
- No real customer data, network credentials or provider outage checks are required. The IP 192.0.2.10 is a documentation example.
- Human review is a local demo decision, not authenticated approval or factual verification. Reinvestigation records a request, not a rerun. Audit records are not tamper-proof.
- Classification and retrieval thresholds are provisional; no held-out accuracy evaluation. Health checks verify API response, not model readiness.
- Dependencies are version ranges, not a lockfile. Single-node deployment is not high availability.
- Runtime data and credentials must never be committed. Ignore rules are safeguards, not a guarantee.

## Azure roadmap (not deployed)

A future deployment could use Azure Container Registry, Azure Kubernetes Service, private model serving, persistent storage, managed identities, Key Vault and Azure Monitor. The local manifest requires adaptation, authentication, resource limits and security review before cloud use. No Azure resources have been provisioned.

## Repository layout

`app.py`: API; `engine.py`: log parsing, classification and storage; `agent.py`: graph and evidence validation; `index.html`: dashboard; `data/knowledge.json`: generic synthetic knowledge; `tests/`: automated tests; `compose.yaml` and `deployment.yaml`: local deployment; `.github/workflows/test.yml`: CI configuration.
