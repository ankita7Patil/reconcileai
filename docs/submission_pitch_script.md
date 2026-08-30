# ReconcileAI — Submission Pitch Video Guide

This guide contains the exact 5-minute narration script and screen choreography plan for your **Razorpay AI Builder Track 4** submission video. 

---

## Presentation Metadata
* **Submission Title**: ReconcileAI — Autonomous Payment & Finance Reconciliation Controller
* **Live Frontend**: https://reconcileai-henna.vercel.app
* **Live Backend**: https://reconcileai-jtsw.onrender.com
* **GitHub Repository**: https://github.com/ankita7Patil/reconcileai
* **Target Video Length**: 5 Minutes (300 seconds)

---

## Video Storyboard & Choreography

### 🎥 Segment 1: Introduction & The Problem (0:00 – 0:35)
* **Screen Focus**: Live Frontend Dashboard (empty or before data load state).
* **Screen Actions**:
  * **0:00**: Show the clean, modern dashboard layout. Hover over the empty state cards to show the responsive UI.
  * **0:15**: Smoothly scroll down the page to showcase the empty trend graphs and status cards.

```
[Voiceover Narration]
"Financial reconciliation is a critical but highly manual process for modern finance teams. Competing sources of payments, settlements, invoices, and bank statements often require tedious, repetitive comparisons to catch amount mismatches, delays, and duplicates. 

This manual investigation consumes hundreds of human hours every week. ReconcileAI is designed to automate this workflow completely, matching high-confidence transactions instantly while keeping humans securely in control of complex financial exceptions."
```

---

### 🎥 Segment 2: The Solution Overview (0:35 – 1:10)
* **Screen Focus**: Dashboard (with loaded metrics or transitioning).
* **Screen Actions**:
  * **0:35**: Click on the **Data & Pipeline** tab in the sidebar navigation.
  * **0:50**: Hover over the four source data boxes (Payments, Settlements, Invoices, Bank Transactions) to highlight the multi-source design.

```
[Voiceover Narration]
"ReconcileAI brings these multi-source workflows into a single, intelligent financial operations console. By integrating rule-based reconciliation with an AI investigation layer, the platform automates high-confidence matches, flags discrepancies like amount differences or missing settlements, and packages all exception details into a structured manual review queue. 

Rather than blindly committing transactions, the engine ensures every auto-reconciled record is backed by clear audit evidence and transparent metrics."
```

---

### 🎥 Segment 3: Live Product Demo (1:10 – 3:20)
* **Screen Focus**: Data & Pipeline Page → Dashboard → Exception Details → Transactions → Audit Log.
* **Screen Actions**:
  * **1:10**: On the **Data & Pipeline** page, click the **Load Demo Dataset** button.
  * **1:20**: Watch the counts update to **515 Payments**, **500 Settlements**, **500 Invoices**, and **500 Bank Transactions**.
  * **1:35**: Click the **Run Reconciliation** button in the top right corner. Wait for the loading animation to finish (about 5-10 seconds) and the success toast to appear.
  * **1:50**: Navigate to the **Dashboard** page. Point out the updated charts: the Ground-Truth Match Rate (**97.85%**), the Auto-Reconciliation Rate (**72.84%**), and the **163 unresolved exceptions**.
  * **2:10**: Click on the **Exceptions** tab in the sidebar. Show the list of exceptions. Click on a record with type `amount_mismatch` or `duplicate_transaction`.
  * **2:25**: Highlight the **AI Investigation Details** box. Explain how the agent analyzes the transaction discrepancies and provides a recommended action.
  * **2:40**: Demonstrate the manual review flow: click the **Approve** or **Resolve** button on the exception, add a review note (e.g., *"Fee difference verified and approved"*), and submit.
  * **2:55**: Navigate to the **Transactions** page. Hover over a few entries to show the full matching state.
  * **3:10**: Go to the **Audit Log** tab. Show that the demo load, reconciliation run, and manual review actions have been written as immutable audit events.

```
[Voiceover Narration]
"Let’s look at ReconcileAI in action. We start on our Data Pipeline console, where we can ingest files for payments, settlements, invoices, and bank statements. Clicking 'Load Demo Dataset' pulls our mock production dataset. Now, we trigger our Reconciliation engine. 

As the run finishes, our dashboard instantly updates. We see an Auto-Reconciliation rate of 72.84%. For the remaining 27.16% of records, the system flags them as exceptions and halts automatic booking. 

Navigating to the Exceptions page, we see structured details for each discrepancy. For instance, this amount mismatch exception shows the exact difference. The AI controller immediately provides a clear investigation summary and a recommended resolution. A human reviewer can inspect this recommendation, add notes, and finalize the decision. 

Every action, including data uploads and reviews, is recorded in our immutable audit trail to maintain absolute compliance."
```

---

### 🎥 Segment 4: AI & Technical Architecture (3:20 – 4:10)
* **Screen Focus**: AI Controller / Settings Page.
* **Screen Actions**:
  * **3:20**: Navigate to the **Settings** page. Hover over the environment variables and API keys fields (ensure values are hidden or placeholders are displayed).
  * **3:45**: Navigate to the **AI Controller** page to display the conversational chatbot. Ask the chatbot a simple question: *"What is the main reason for our unresolved exception amount?"* and wait for the response.

```
[Voiceover Narration]
"Under the hood, ReconcileAI uses a modern, production-grade tech stack. The frontend is built with React, TypeScript, Vite, and Tailwind CSS for a premium, high-performance UI. The backend uses FastAPI and Python, connected to a robust PostgreSQL database in production.

Our core matching logic runs on a deterministic, rule-based scoring engine. It compares transaction identifiers, dates, and amounts to compute confidence scores. If a match is questionable, the AI investigation layer is invoked. 

Crucially, the platform includes a deterministic offline fallback model. Even if external LLM providers are offline, the application remains fully functional, generating structured investigations without interrupting the finance workflow."
```

---

### 🎥 Segment 5: Validation & Results (4:10 – 4:40)
* **Screen Focus**: Dashboard metrics (zoom in on the main charts).
* **Screen Actions**:
  * **4:10**: Zoom in on the **Ground-Truth Match Rate** chart showing **97.85%**.
  * **4:25**: Highlight the **Auto-Reconciliation Rate** (**72.84%**) and the **Manual Review Rate** (**27.16%**).

```
[Voiceover Narration]
"We validated the accuracy of the reconciliation rules against a ground-truth dataset of over 500 records. ReconcileAI achieved a Ground-Truth Match Rate of 97.85% with an F1 score of 92.09%, demonstrating elite precision and recall. 

In production, the backend, frontend, database connection, and CORS configurations have been fully validated, with all thirteen automated integration tests passing successfully."
```

---

### 🎥 Segment 6: Conclusion (4:40 – 5:00)
* **Screen Focus**: Return to the main Dashboard view.
* **Screen Actions**:
  * **4:40**: Display the clean, beautiful top overview of the dashboard.
  * **4:55**: Hover over the ReconcileAI logo in the top-left corner.

```
[Voiceover Narration]
"ReconcileAI is not just a reconciliation script. It is an end-to-end financial operations system that seamlessly combines rule-based automation, AI-powered insights, human reviews, and rigorous audit trails. 

Our goal is to eliminate repetitive financial work while keeping every decision transparent, explainable, and under human control. ReconcileAI — intelligent reconciliation with human oversight. Thank you."
```

---

## 💡 Presenter Pro-Tips
1. **Zoom Level**: Set your browser zoom to **110%** or **120%** so the numbers and charts are clearly legible in the video.
2. **Cursor Movement**: Move your cursor slowly and deliberately. Avoid erratic movements or hovering over unrelated page elements while speaking.
3. **No Secrets Exposed**: The settings page is designed to keep API keys hidden under password mask inputs, but verify that no personal information or keys are visible in the settings form before recording.
4. **Transition Timing**: Trigger navigation clicks exactly 1-2 seconds *before* you transition to talking about the next topic, ensuring the visual loads right as your narration reaches it.
