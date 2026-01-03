# 🏗️ Updated System Architecture
# Bank Statement Converter (with Google Storage + Rules Engine)

## 1️⃣ Updated High-Level Flow (with GCS)

```mermaid
graph TD
    User[Web UI] -->|HTTPS Signed Upload URL| GCS[Google Cloud Storage]
    GCS -->|Object Finalize Event| Orch[Processing Orchestrator]
    Orch --> Parse[Parsing Engine]
    Orch --> OCR[OCR Service]
    Parse --> Norm[Normalization Engine]
    OCR --> Norm
    Norm --> Rules[Rules Engine]
    Rules --> QA[Validation & QA Engine]
    QA --> Enrich[Enrichment / AI]
    Enrich --> Export[Export Engine]
    Export --> Download[Download Signed URL]
```

## 2️⃣ Google Cloud Storage (GCS) Integration

### Bucket Strategy

| Bucket | Purpose | Retention |
| :--- | :--- | :--- |
| `statement-uploads` | Original PDFs, CSVs, Excel | Auto-delete (24–72 hrs) |
| `statement-processed` | Normalized JSON | Auto-delete (7 days) |
| `statement-exports` | CSV/XLS/JSON outputs | Auto-delete (7–30 days) |

### Upload Flow

1.  Backend generates signed upload URL
2.  Frontend uploads file directly to GCS
3.  GCS emits Object Finalize Event
4.  Event triggers processing pipeline

**✅ Benefits**

*   No large files through backend
*   Scales cheaply
*   Secure, time-limited access

## 3️⃣ Processing Orchestrator (GCP)

**Recommended:** Cloud Run + Pub/Sub or Cloud Workflows

**Responsibilities:**

*   Track job lifecycle
*   Retry failed steps
*   Handle batch uploads
*   Emit progress events

**Job State Example:**

```json
{
  "job_id": "abc123",
  "status": "RULES_APPLIED",
  "input_file": "gs://statement-uploads/file.pdf",
  "output_json": "gs://statement-processed/job.json"
}
```

## 4️⃣ Rules Engine (NEW – Core Feature)

**Purpose:** Apply user-defined and system-defined rules to transactions.

## 5️⃣ Rules Engine Architecture

```
[ Normalized Transactions ]
            |
            v
[ Rule Loader ]
            |
            v
[ Rule Evaluator ]
            |
            v
[ Action Executor ]
            |
            v
[ Updated Transactions ]
```

## 6️⃣ Rule Definition Format (JSON / YAML)

**Example Rule:**

```json
{
  "rule_id": "rule_001",
  "priority": 10,
  "conditions": {
    "description_contains": ["uber", "lyft"],
    "amount_gt": 0
  },
  "actions": {
    "set_category": "Transport",
    "set_tags": ["ride_hailing"]
  }
}
```

## 7️⃣ Supported Rule Conditions

| Type | Example |
| :--- | :--- |
| Text match | `description_contains` |
| Regex | `description_regex` |
| Amount | `amount_gt`, `amount_lt` |
| Date | `date_between` |
| Currency | `currency_equals` |
| Account | `account_id` |

## 8️⃣ Supported Rule Actions

| Action | Effect |
| :--- | :--- |
| `set_category` | Assign category |
| `rename_description` | Replace merchant name |
| `flag_transaction` | Add warning |
| `split_transaction` | Split one row into many |
| `ignore_transaction` | Remove row |

## 9️⃣ Rule Priority & Conflict Resolution

*   Rules processed top-down by priority
*   First-match or multi-match configurable
*   **Rule sets:**
    *   System rules
    *   User rules
    *   Organization rules

## 🔟 Rule Evaluation Pseudocode

```python
for tx in transactions:
    for rule in sorted(rules, key=lambda r: r.priority):
        if rule.matches(tx):
            apply_actions(tx, rule.actions)
            if rule.stop_processing:
                break
```

## 1️⃣1️⃣ Rule Storage

**Database Options:**

| Data | Storage |
| :--- | :--- |
| Rules | PostgreSQL (JSONB) |
| Templates | PostgreSQL / Firestore |
| Cache | Redis |

## 1️⃣2️⃣ Rules UI (Frontend)

**Features:**

*   Rule builder (no code)
*   Condition dropdowns
*   Action preview
*   Test rule against sample data
*   Enable/disable rules

## 1️⃣3️⃣ GCS Security & Compliance

**Best Practices:**

*   Bucket-level IAM
*   Signed URLs (15–60 min)
*   Server-side encryption
*   Lifecycle policies

## 1️⃣4️⃣ Export & Download (GCS)

*   Export files saved to `statement-exports`
*   Signed download URLs
*   Webhooks for API users

## 1️⃣5️⃣ Deployment (GCP)

```
Cloud CDN
   |
Cloud Load Balancer
   |
Cloud Run (API)
   |
Pub/Sub
   |
Cloud Run Workers
   |
Google Cloud Storage
```
