# ReconcileAI Evaluation Methodology

This document outlines the metrics, logic, and methodology used in evaluating the ReconcileAI autonomous reconciliation controller against synthetic ground-truth datasets.

## Key Terminology

- **Ground Truth**: The reference dataset containing actual payment, settlement, invoice, and bank ledger records along with their pre-determined expected reconciliation states.
- **Eligible Ground-Truth Records**: Payments that are theoretically matchable because matching settlement records exist in the ground truth. This excludes duplicate payments, unknown transactions (settlements without payments), and missing settlements.
- **True Exception**: Any transaction designated in the ground truth as having an exception (e.g. amount mismatch, fee difference, delayed settlement, duplicate, partial settlement, etc.).
- **Detected Exception**: An exception flagged by the reconciliation engine and recorded in the `exceptions` database table.

---

## Metric Formulas & Descriptions

### 1. Total Eligible Records
The count of ground-truth transactions that are designated as eligible for automatic/deterministic matching.
- **Formula**:
  $$\text{Total Eligible Records} = \sum [\text{transaction} \in \text{Ground Truth} \mid \text{eligible} = \text{True}]$$

### 2. Correctly Reconciled Records
The count of eligible transactions where the reconciliation engine's status exactly matches the ground-truth expected status.
- **Formula**:
  $$\text{Correctly Reconciled Records} = \sum [\text{transaction} \in \text{Eligible} \mid \text{Engine Status} == \text{Expected Status}]$$

### 3. Ground-Truth Match Rate
Percentage of eligible records that were correctly identified and reconciled by the engine.
- **Formula**:
  $$\text{Ground-Truth Match Rate} = \frac{\text{Correctly Reconciled Records}}{\text{Total Eligible Records}} \times 100\%$$

### 4. Exception Precision
The percentage of detected exceptions that are true exceptions.
- **Formula**:
  $$\text{Exception Precision} = \frac{TP}{TP + FP} \times 100\%$$
  where $TP$ (True Positive) is the count of correctly detected exceptions, and $FP$ (False Positive) is the count of non-exception records flagged as exceptions.

### 5. Exception Recall
The percentage of true exceptions that were successfully detected by the engine.
- **Formula**:
  $$\text{Exception Recall} = \frac{TP}{TP + FN} \times 100\%$$
  where $FN$ (False Negative) is the count of true exceptions that the engine missed.

### 6. F1 Score
The harmonic mean of precision and recall.
- **Formula**:
  $$\text{F1 Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

### 7. False Positive Rate (FPR)
The percentage of clean/correct transactions incorrectly flagged as exceptions.
- **Formula**:
  $$\text{False Positive Rate} = \frac{FP}{FP + TN} \times 100\%$$
  where $TN$ (True Negative) is the count of clean transactions correctly ignored by the exception engine.

### 8. Auto-Reconciliation Rate
The proportion of all processed records that were auto-reconciled without requiring human intervention (confidence $\ge 90\%$).
- **Formula**:
  $$\text{Auto-Reconciliation Rate} = \frac{\text{Auto Reconciled Results}}{\text{Total Reconciled Results}} \times 100\%$$

### 9. Manual Review Rate
The proportion of all processed records flagged as requiring human review (confidence $< 90\%$ or explicit exception block).
- **Formula**:
  $$\text{Manual Review Rate} = \frac{\text{Manual Review Required Results}}{\text{Total Reconciled Results}} \times 100\%$$

### 10. Unresolved Exception Count
The count of exceptions currently pending manual reviewer action.
- **Formula**:
  $$\text{Unresolved Exception Count} = \text{count of exceptions with status PENDING or UNRESOLVED}$$

### 11. Total Reconciled Amount
The total expected transaction amount of all successfully reconciled records (status `matched` or `matched_fee_difference`).

### 12. Total Unresolved Amount
The total expected transaction amount of all unresolved/exception records.

### 13. Processing Time
The time taken in seconds to run the evaluation process.

### 14. Records Per Second
The throughput rate of the engine during the evaluation run.
- **Formula**:
  $$\text{Records Per Second} = \frac{\text{Total Results}}{\text{Processing Time}}$$

---

## Reconciliation Rate Metrics Comparison

ReconcileAI reports two distinct match/reconciliation rates to provide both algorithmic precision checks and daily business efficiency tracking:

| Metric | Target | Formula | Value (Demo Data) | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Ground-Truth Match Rate** | Algorithmic Accuracy | $\frac{\text{Correctly Reconciled Eligible Records}}{\text{Total Eligible Records}}$ | **97.85%** | Evaluates the engine's rule accuracy. Evaluates only *eligible* transactions (excludes duplicates, missing settlements, and unknown settlements). |
| **Auto-Reconciliation Rate** | Automation / Operations | $\frac{\text{Matched + Matched Fee Diff}}{\text{Total Ingested Results}}$ | **72.84%** | Tracks business efficiency. Incorporates all ingested payments and orphan settlements, showing the percentage processed cleanly without review. |

