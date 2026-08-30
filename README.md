# ReconcileAI

## Autonomous Payment & Finance Reconciliation Controller

> An AI-powered financial reconciliation platform that automatically matches payments, settlements, invoices, and bank records, identifies exceptions, assists investigation, and keeps every decision auditable.

---

## 🚀 Overview

**ReconcileAI** is an intelligent finance reconciliation system built for:

**Razorpay AI Builder — Track 4: AI Finance Controller**

Financial reconciliation is often a repetitive and time-consuming process. Finance teams need to compare records from multiple sources, identify mismatches, investigate exceptions, and manually record decisions.

ReconcileAI brings this entire workflow into a single platform.

It combines:

- Deterministic transaction matching
- Automated exception detection
- Confidence-based reconciliation
- AI-assisted investigation
- Human-in-the-loop review
- Audit logging
- Performance evaluation

The goal is simple:

> **Automate routine reconciliation while keeping humans in control of important financial decisions.**

---

# 🎯 Problem Statement

Financial systems generate large amounts of transaction data from different sources.

For example:

- Payment records
- Settlement records
- Invoice records
- Bank records

These records may not always match because of:

- Amount differences
- Processing fees
- Duplicate transactions
- Delayed settlements
- Partial settlements
- Missing transactions
- Unknown transactions

Manually identifying and investigating these differences is slow and error-prone.

Finance teams need a system that can automatically identify what matches, what does not, and what requires human attention.

---

# 💡 Our Solution

ReconcileAI provides an end-to-end reconciliation workflow.

Instead of manually checking every transaction, the system:

1. Ingests financial data
2. Validates and processes records
3. Matches related transactions
4. Calculates confidence
5. Identifies unmatched or suspicious records
6. Classifies exceptions
7. Investigates exceptions using AI
8. Allows a finance controller to review the result
9. Records the final decision
10. Maintains an audit trail

This allows finance teams to focus their time on **exceptions and decisions rather than repetitive data comparison.**

---

# 🎯 Project Objectives

The main objectives of ReconcileAI are:

- Automate financial reconciliation
- Reduce repetitive manual finance operations
- Match transactions across multiple financial data sources
- Detect discrepancies automatically
- Classify financial exceptions
- Prioritize transactions that require human attention
- Provide AI-assisted investigation
- Maintain transparent and auditable decisions
- Measure reconciliation performance against ground truth

---

# ✨ Key Features

## 1. Precision Reconciliation Engine

The reconciliation engine evaluates financial records across:

- Payments
- Settlements
- Invoices
- Bank records

It uses deterministic matching rules and confidence thresholds to determine whether records can be reconciled.

The engine distinguishes between:

- Successfully reconciled records
- Records requiring review
- Unresolved transactions

---

## 2. Automated Exception Classification

When transactions cannot be normally reconciled, ReconcileAI identifies the type of exception.

Supported exception categories include:

- Amount mismatch
- Fee difference
- Duplicate transaction
- Delayed settlement
- Partial settlement
- Unknown transaction

This makes exception handling easier for finance controllers.

---

## 3. 🤖 Dual-Mode AI Investigation

ReconcileAI supports two AI investigation modes.

### Mode 1 — LLM-Powered Investigation

When a Gemini or OpenAI API key is available, the system can use an LLM to investigate financial exceptions and generate structured reasoning.

### Mode 2 — Deterministic Offline Fallback

If an external AI provider is unavailable or no API key is configured, the system automatically uses a deterministic fallback.

This means the core reconciliation workflow does not completely depend on an external AI service.

---

## 4. 👨‍💼 Human-in-the-Loop Review

AI assists the finance controller, but the final decision remains with the human reviewer.

Controllers can inspect:

- Transaction information
- Matching evidence
- Exception category
- Confidence information
- AI-generated reasoning

They can then make a decision:

**Approve**

**Reject**

**Unresolved**

This approach provides human oversight for important financial decisions.

---

## 5. 📋 Comprehensive Audit Trail

ReconcileAI records important actions performed inside the system.

The audit trail can include:

- Reconciliation actions
- Manual review decisions
- System actions
- Report exports
- Timestamps

This provides transparency and makes financial decisions easier to trace.

---

## 6. 📊 Evaluation Harness

The project includes a dedicated evaluation pipeline.

The evaluation system compares reconciliation results against a ground-truth dataset and dynamically calculates performance metrics.

The project uses a **510-record ground-truth dataset** for evaluation.

---

# 🔄 End-to-End Workflow

```text
                    Financial Data
                          │
          ┌───────────────┼────────────────┐
          │               │                │
          ▼               ▼                ▼
      Payments       Settlements        Invoices
          │               │                │
          └───────────────┼────────────────┘
                          │
                          ▼
                    Bank Records
                          │
                          ▼
                 ┌─────────────────┐
                 │ Data Ingestion  │
                 │ & Validation    │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │ Reconciliation  │
                 │ Engine          │
                 └────────┬────────┘
                          │
                ┌─────────┴─────────┐
                │                   │
                ▼                   ▼
         Reconciled Records     Exceptions
                                    │
                                    ▼
                           ┌─────────────────┐
                           │ AI Investigation│
                           └────────┬────────┘
                                    │
                                    ▼
                           ┌─────────────────┐
                           │ Human Review    │
                           └────────┬────────┘
                                    │
                     ┌──────────────┼──────────────┐
                     ▼              ▼              ▼
                  Approve         Reject       Unresolved
                     │              │              │
                     └──────────────┼──────────────┘
                                    ▼
                           ┌─────────────────┐
                           │   Audit Trail   │
                           │   & Reporting   │
                           └─────────────────┘
