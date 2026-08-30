# ReconcileAI — Autonomous Payment & Finance Reconciliation Controller

ReconcileAI is a production-ready, autonomous finance reconciliation system designed to automate matching between payments, settlements, invoices, and bank records. Built for the Razorpay AI Builder Track 4 final submission, it features deterministic precise matching, automated exception classification, and dual-mode AI investigation (using Gemini/OpenAI or an offline deterministic fallback).

---

## Key Features

1. **Precision Reconciliation Engine**: Evaluates payment records against settlements, invoices, and bank feeds with strict matching rules and confidence thresholds.
2. **Automated Exception Classification**: Identifies and flags anomalies like amount mismatches, fee differences, duplicate transactions, delayed settlements, partial settlements, and unknown transactions.
3. **Dual-Mode AI Investigation**:
   - **Mode 1 (LLM-Powered)**: Conducts advanced reasoning on exceptions if a Gemini or OpenAI API key is set.
   - **Mode 2 (Offline Fallback)**: Automatically falls back to deterministic structured reasoning when no API keys are provided.
4. **Interactive Manual Review Portal**: Allows finance controllers to inspect exceptions, view generated evidence/reasoning, and record decisions (Approve, Reject, or Unresolved).
5. **Comprehensive Audit Logging**: Permanently logs system actions, manual review decisions, and report exports with real timestamps for compliance.
6. **Detailed Evaluation Harness**: Measures performance against a 510-record ground-truth dataset with detailed metrics calculated dynamically.

---

## Technical Stack

- **Backend**: FastAPI, SQLAlchemy, SQLite, Pytest, Uvicorn, Pydantic Settings.
- **Frontend**: React, Vite, Tailwind CSS, Lucide Icons, Recharts, TypeScript.

---

## Project Structure

```
reconcileai/
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── agents/           # Finance AI controller
│   │   ├── api/              # API routes (core, upload, dashboard, review)
│   │   ├── database/         # SQLite connection & initialization
│   │   ├── llm/              # LLM provider switching & offline fallback
│   │   ├── models/           # SQLAlchemy schemas (Payment, AuditLog, etc.)
│   │   └── services/         # Reconciliation, ingestion, audit, evaluation
├── data/
│   ├── demo/                 # Generated synthetic financial datasets
│   └── generate_dataset.py   # Synthesizer script for demo/evaluation data
├── docs/                     # Documentation files
│   ├── architecture.md       # Architectural overview
│   └── evaluation.md         # Detailed evaluation metric calculations
├── evaluation/
│   └── evaluate.py           # Evaluation runner script
├── src/                      # React / TypeScript frontend codebase
├── tests/                    # Pytest test suite (100% passing)
├── package.json              # Frontend packages
└── requirements.txt          # Python dependencies
```

---

## Getting Started

### 1. Backend Setup & Dataset Generation

Clone the repository and install the Python dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file from the example:

```bash
copy .env.example .env
```

Generate the demo and evaluation datasets (creates 515 payments, 500 settlements, 500 invoices, 500 bank records, and ground truth):

```bash
python data/generate_dataset.py
```

Run the backend server:

```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

The API will be available at `http://127.0.0.1:8000/`.

### 2. Frontend Setup

Install the packages and run the frontend development server:

```bash
npm install
npm run dev
```

Open `http://localhost:5173/` in your browser.

---

## Running the Evaluation Script

To run the evaluation runner and generate the performance report against ground truth, execute:

```bash
python evaluation/evaluate.py
```

### Expected Output Metrics
- **Total eligible records**: 465
- **Correctly reconciled records**: 455
- **Ground-Truth Match Rate**: 97.85%
- **Exception Precision**: ~86.49%
- **Exception Recall**: ~98.46%
- **F1 Score**: ~92.09%
- **False Positive Rate**: ~5.26%
- **Auto-Reconciliation Rate**: 72.84%
- **Manual Review Rate**: 27.16%

---

## Running the Tests

A comprehensive 13-test test suite is provided to validate health, matching, exception handling, manual reviews, audit trails, and evaluation calculations:

```bash
python -m pytest
```

---

## Production Deployment Environment Variables

Configure these variables in your hosting environment to prepare ReconcileAI for production:

* **`APP_ENV`**: Set to `production` (disables raw exception stack traces).
* **`DATABASE_URL`**: SQL Database URI (e.g. `sqlite:///./reconcileai.db` or your production PostgreSQL database URL).
* **`FRONTEND_ORIGIN`**: The URL of your hosted React frontend (e.g. `https://reconcileai.example.com`). This ensures secure CORS headers without wildcard rules. Defaults to `http://localhost:5173` for development.
* **`VITE_API_BASE`**: The URL of your hosted FastAPI backend (e.g. `https://api.reconcileai.example.com`) used by the React client. Defaults to `http://127.0.0.1:8000` for development.

