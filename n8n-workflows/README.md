## AttorneyAI n8n Workflows

This folder contains production-ready n8n workflows for automating AttorneyAI call handling and back-office ops.

Workflows:

- `workflow1_vapi_call_intake_crm.json` – VAPI call intake → CRM
- `workflow2_appointment_booking_reminders.json` – Appointment booking & reminders
- `workflow3_document_collection.json` – Document collection & ingestion
- `workflow4_lead_scoring_routing.json` – Lead scoring & routing

### Setup

1. **Copy env template**

```bash
cp n8n-workflows/env.template n8n.env
```

Fill in:

- CRM, DMS, reminder, lead analyzer, marketing endpoints
- Slack and Twilio credentials
- AttorneyAI routing and doc checklist JSON

2. **Configure n8n**

- In n8n, set environment variables from `n8n.env` (or connect via Docker).
- Create credentials:
  - `crmAuth` (HTTP Basic / header auth)
  - `postgresLogging` (Postgres DB for logs/scores)
  - `gcalAuth` (Google Calendar API)
  - `twilioAuth` (Twilio Account SID + auth token)

3. **Import workflows**

- In n8n UI → *Import from file* → choose each JSON in `n8n-workflows/`.

### Testing

Use `test_data_examples.json` as sample payloads.

- **Workflow 1** (Call intake):  
  - Trigger: `POST` to `/webhook/attorneyai/call-intake` with `workflow1_call_intake`.
  - Expect: contact created/updated in CRM, matter created, Slack notification, log in Postgres.

- **Workflow 2** (Appointments):  
  - Trigger: `POST` to `/webhook/attorneyai/appointment-booked` with `workflow2_appointment`.
  - Expect: calendar event created, SMS + email sent, reminders scheduled, CRM appointment + task created.

- **Workflow 3** (Document collection):  
  - Step 1: `POST` to `/webhook/attorneyai/doc-collection` with `workflow3_doc_collection`.
  - Step 2: when client uploads, DMS triggers `POST` to `/webhook/attorneyai/doc-uploaded` with `workflow3_doc_uploaded`.
  - Expect: presigned link generated, email sent, virus scan + OCR, doc stored in DMS, lawyer notified, thank-you SMS, RAG ingestion trigger.

- **Workflow 4** (Lead scoring):  
  - Trigger: `POST` to `/webhook/attorneyai/lead-scoring` with `workflow4_lead_scoring`.
  - Expect: call transcript analyzed, lead score logged to Postgres, hot/warm/cold branches executed.

### Error Handling & Idempotency

- Each workflow includes an **Error Notifier (Slack)** HTTP node to report failures.
- Idempotency:
  - Use stable `callId` / `appointmentId` / `caseId` when logging or updating CRM/DMS.
  - External services (CRM, DMS, reminder service) should treat repeated requests with the same IDs as upserts.

### Visual Layout (Canvas Descriptions)

- **Workflow 1**: Horizontal flow left→right from `VAPI Call Ended Webhook` → `Set Call Data` → client lookup/creation branch → `Create Case` → `Assign Lawyer` → Slack + Postgres logging nodes at the far right.
- **Workflow 2**: Central spine from `VAPI Appointment Webhook` through calendar check, then fan-out to SMS/email, then converge to reminder scheduling, CRM update, and lawyer task.
- **Workflow 3**: Upper row for qualified case → upload link + email; lower row for upload webhook → scan → OCR → DMS store → notifications → RAG trigger.
- **Workflow 4**: Straight flow from webhook → LLM analyzer → score computation → Postgres log, then three vertical branches for hot, warm, and cold actions.

