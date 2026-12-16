# Personal Finance Tracker (CLI + GCP Serverless Microservice)

A personal finance tracking system demonstrating end-to-end engineering evolution: originally built as a zero-dependency **Python CLI** (`main.py` / `storage.py`) and re-architected into a cloud-native **FastAPI** microservice deployed on **Google Cloud Run**, backed by **Cloud Firestore**, secured with **Secret Manager** and least-privilege **IAM**, automated via **Cloud Build CI/CD**, and codified with **Terraform Infrastructure as Code (IaC)**.

---

## Cloud Architecture Overview (Phase 2 — Production GCP)

    GitHub (main)
       │
       ▼  (Push Trigger)
    Cloud Build CI/CD (cloudbuild.yaml)
       ├── 1. Run Automated Pytest / Unittest Suite
       ├── 2. Build Hardened Docker Container
       ├── 3. Push Image to Artifact Registry (europe-west2)
       └── 4. Deploy Revision to Cloud Run v2 ($COMMIT_SHA)
                │
                ├── Runtime Identity: finance-tracker-sa (Least-Privilege IAM)
                ├── Secret Injection: Secret Manager (FINANCE_API_KEY)
                └── Persistence: Cloud Firestore (Native Mode)

    Terraform IaC (terraform/)
       └── Provisions & manages Service Account, IAM roles, Secret Manager,
           Artifact Registry, and Cloud Run v2 autoscaling guardrails (0–3 instances)

---

## Key Cloud Engineering Highlights

* **Zero-Trust Security & Least Privilege:**
  * API endpoints enforce constant-time `X-API-Key` header validation (`hmac.compare_digest`), while `/health` remains open for liveness probes.
  * Cloud Run executes under a dedicated runtime service account (`finance-tracker-sa`) scoped strictly to `roles/datastore.user` and `roles/secretmanager.secretAccessor`.
  * Credentials are injected at runtime from **Google Secret Manager**—never baked into container images or committed to source control.
* **FinOps & Serverless Efficiency:**
  * Configured with `min_instance_count = 0` (scale-to-zero when idle) and `max_instance_count = 3` to eliminate idle compute spend while preventing runaway scaling costs.
* **CI/CD & IaC Harmony:**
  * `cloudbuild.yaml` enforces a test-first gate (`pytest`) before building and deploying immutable `$COMMIT_SHA` images.
  * `terraform/main.tf` uses `lifecycle { ignore_changes }` on container image tags and GCP-managed metadata so Cloud Build deployments and Terraform state remain drift-free.

---

## Project Structure

    Project-1-Personal-Finance-Tracker/
    ├── app.py                  # FastAPI application, Pydantic schemas & Firestore CRUD
    ├── test_tracker.py         # Automated unit & API endpoint test suite
    ├── requirements.txt        # Pinned Python dependencies
    ├── Dockerfile              # Hardened non-root production container image
    ├── .dockerignore           # Build context hygiene
    ├── cloudbuild.yaml         # Automated test, build, push & Cloud Run deploy pipeline
    ├── main.py                 # (Phase 1 CLI) Menu loop, input checks & category calculations
    ├── storage.py              # (Phase 1 CLI) JSON persistence layer
    ├── .gitignore              # Excludes local data (transactions.json) & Terraform state
    └── terraform/
        ├── provider.tf         # Terraform & hashicorp/google provider configuration
        ├── variables.tf        # Parameterized project, region & service inputs
        ├── main.tf             # GCP infrastructure resources & IAM bindings
        └── outputs.tf          # Live Cloud Run URL & service account outputs

---

## Cloud API Endpoints

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | No | Service health and readiness probe |
| `POST` | `/transactions` | `X-API-Key` | Record a new income or expense transaction |
| `GET` | `/transactions` | `X-API-Key` | Retrieve recorded transactions |
| `GET` | `/summary` | `X-API-Key` | Calculate total income, expenses, and net balance |

---

## Quickstart & Deployment

### 1. Run Cloud API Locally & Execute Tests
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    pytest -v
    uvicorn app:app --reload --port 8000

### 2. Provision GCP Infrastructure with Terraform
    cd terraform
    terraform init
    terraform plan
    terraform apply

### 3. Deploy via Cloud Build
Pushing to `main` automatically triggers `cloudbuild.yaml`, or trigger a build manually:

    gcloud builds submit --config cloudbuild.yaml .

---

## Phase 1: Original Standalone Python CLI

The repository also retains the original zero-dependency command-line interface (`main.py` and `storage.py`) built with Python's standard `json` and `pathlib` modules:

* **Interactive 5-Option Menu:** Add transactions, view or filter history, check category totals, delete entries, or exit.
* **Smart Input Validation & Suggestions:** Enforces positive numeric amounts (`try/except`), blocks blank or numeric-only categories, suggests prior categories as numbered shortcuts, and validates `DD-MM-YYYY` dates.
* **Filtering, Live Balance & Category Summary:** Uses list comprehensions to filter by category or month (`MM-YYYY`), calculate net balance, and aggregate totals by category.
* **Auto-Saving & Safe Loading:** `storage.py` persists entries automatically to `transactions.json` (gitignored) while safely handling missing or empty files.

### Run the Standalone CLI
    git clone https://github.com/wilfb-debug/Project-1-Personal-Finance-Tracker.git
    cd Project-1-Personal-Finance-Tracker
    python3 main.py

    === Personal Finance Tracker ===
    1. Add Transaction
    2. View Transactions
    3. Category Summary
    4. Delete Transaction
    5. Exit
    Select an option (1-5): 1
    Enter amount: 240
    Is this 'income' or 'expense'?: expense
    Enter category (e.g., Food, Rent, Salary): Food
    Enter date (DD-MM-YYYY) or press Enter for today: 17-11-2026

    Success! Added and saved expense of 240.00 under 'Food' on 17-11-2026.
