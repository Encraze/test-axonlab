# Voice Assistant for CRM Documentation

A hands-free voice assistant that lets a sales rep document a customer visit by
speaking, then produces a **CRM-ready XML** that extends an existing
contact-planning entry. Built for the Axon Lab AI task.

- **Frontend:** React + TypeScript + Vite, using the Azure Speech JS SDK for
  streaming speech-to-text and spoken prompts (text-to-speech).
- **Backend:** FastAPI — guided-dialog state machine, Azure OpenAI structured
  extraction, deterministic XML rendering + validation, Azure Speech token
  broker. Also serves the built SPA.
- **Packaging:** one Docker image → Azure Container Apps via `azd` (single URL).

> **Azure is required.** There is no mock/offline mode. Without Azure OpenAI +
> Azure Speech credentials the app cannot finalize a session or tokenize the mic.

## How it works

1. Open the app, tap **Document a visit**, allow the microphone.
2. The assistant **speaks** four short questions and **live-transcribes** the
   spoken answers: who you met (name, role, institution) → what was discussed
   (multiple topics) → follow-up actions → optional assessment.
3. The backend sends the transcripts to Azure OpenAI, which returns structured
   data; the XML engine fills empty fields in the existing entry and appends a
   `<visit_documentation>` block — **without modifying any populated node**.
4. Review the summary and generated XML, then **download** it.

## Project layout

```
backend/    FastAPI app + pytest suite
frontend/   React + Vite SPA
infra/      Bicep templates (azd)
Dockerfile  multi-stage: build SPA → serve from FastAPI
```

---

## Prerequisites

- An **Azure subscription**, plus the Azure Developer CLI (`azd`) for deployment,
  or Python 3.11+ / Node 20+ (and optionally Docker) to run locally.
- **Azure OpenAI** with a model deployment that supports **structured outputs**
  (`gpt-4o` ≥ `2024-11-20`, or `gpt-4o-mini`). Subject to per-region quota — see
  [Choosing model / SKU / region](#choosing-model--sku--region).
- **Azure AI Speech** (Cognitive Services, kind `SpeechServices`).

## Configuration

The backend reads these (for **local runs**, put them in `backend/.env`; for
**`azd` deploys** they are provisioned and injected automatically):

```
AZURE_OPENAI_ENDPOINT=https://<resource>.openai.azure.com
AZURE_OPENAI_API_KEY=<key>
AZURE_OPENAI_DEPLOYMENT=gpt-4o            # or gpt-4o-mini — your deployment name
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_SPEECH_KEY=<key>
AZURE_SPEECH_REGION=swedencentral        # your Speech resource's region
CORS_ORIGINS=http://localhost:5173
```

`AZURE_OPENAI_ENDPOINT`/`AZURE_OPENAI_API_KEY` come from the Azure OpenAI
resource's *Keys and Endpoint* blade; `AZURE_OPENAI_DEPLOYMENT` is the deployment
name you gave the model; the Speech key/region come from the Speech resource.

---

## Run locally

**Dev servers** (frontend proxies `/api` to the backend; `localhost` is a secure
context so the mic works):

```bash
# terminal 1
cd backend
python -m venv .venv
.venv\Scripts\activate              # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -e ".[dev]"
uvicorn app.main:app --reload       # :8000

# terminal 2
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

**Single container:**
```bash
docker compose up --build           # http://localhost:8000  (uses backend/.env)
```

Behind a corporate TLS-inspecting proxy, a local Docker build can fail with
`CERTIFICATE_VERIFY_FAILED`. Relax TLS for the build only:
```bash
NPM_STRICT_SSL=false PIP_TRUSTED_HOST="pypi.org files.pythonhosted.org" docker compose up --build
```

## Tests

```bash
cd backend
pip install -e ".[dev]"
pytest -v
```

Hermetic — the Azure clients are patched at the SDK boundary, so no real keys are
needed. Covers the dialog state machine, the XML engine (including the "never
modify a populated node" diff guard), structured extraction, and the API.

---

## Deploy to Azure (single URL)

```bash
azd auth login
azd up
```

`azd up` provisions everything (Log Analytics, Container Apps environment, ACR,
a user-assigned identity, Azure OpenAI + a model deployment, Azure AI Speech, and
the Container App), builds the image **remotely in ACR** (so a corporate proxy
won't break the build), deploys it, and prints **`WEB_URI`** — the public URL.
Tear down with `azd down --purge`.

### Choosing model / SKU / region

Azure OpenAI quota is **per model + SKU + region**, and many subscriptions start
at **0** for `gpt-4o` GlobalStandard. Check what you have at
[Azure AI Foundry → Quota](https://ai.azure.com/managementCenter/quota), then set
any of these before `azd up` (no code changes):

```bash
azd env set AZURE_LOCATION         swedencentral      # a region where you have quota
azd env set AZURE_OPENAI_MODEL     gpt-4o-mini        # mini often has quota when gpt-4o doesn't
azd env set AZURE_OPENAI_SKU       GlobalStandard     # or Standard / DataZoneStandard
azd env set AZURE_OPENAI_CAPACITY  10                 # TPM in thousands
# AZURE_OPENAI_MODEL_VERSION is empty by default → Azure uses the region's current
# default version (avoids deprecation issues); pin one only if you need to.
```

Notes:
- Some regions reject new customers (`RequestDisallowedByAzure: region not
  accepting new customers`) — pick another.
- After a failed provision, Azure soft-deletes Cognitive Services accounts and
  reserves the name. If a retry hits a name conflict, purge it (Portal → **Azure
  AI services → Manage deleted resources → Purge**) or run `azd down --purge`.

---

## XML output contract

The existing entry ([backend/app/xmlgen/existing_entry.xml](backend/app/xmlgen/existing_entry.xml))
stands in for a record already in the CRM (placeholders pre-filled with realistic
sample values). The engine:

- fills existing nodes (`contact_person/name`, `notes`) **only when empty /
  `{{placeholder}}`**, and **never overwrites a node that already holds a value**
  (enforced by a diff guard that fails closed);
- appends one `<visit_documentation>` block (attendee, summary, topics, typed
  follow-up actions, assessment, metadata).

The LLM returns structured data only — the XML is rendered deterministically in
code, so output is always well-formed.

## Privacy

Sessions are kept **in memory only**; no audio or transcripts are persisted. A
production deployment for healthcare data would additionally need consent capture,
retention controls, a Data Processing Agreement, and access controls.
