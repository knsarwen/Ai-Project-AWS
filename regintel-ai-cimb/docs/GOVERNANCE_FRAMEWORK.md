# RegIntel AI: Governance & Compliance Framework

## AI Governance Framework for CIMB Bank Berhad

**Document Classification:** Confidential - Governance & Risk  
**Version:** 1.0  
**Date:** July 2025  
**Audience:** Board of Directors, Group CCO, Group CRO, Compliance Technology Team, Internal Audit  

---

## Table of Contents

1. [Governance Principles](#1-governance-principles)
2. [Guardrails Architecture](#2-guardrails-architecture)
3. [Human-in-the-Loop Controls](#3-human-in-the-loop-controls)
4. [Audit Trail Requirements](#4-audit-trail-requirements)
5. [RBAC Design](#5-rbac-design)
6. [Data Privacy](#6-data-privacy)
7. [Model Governance](#7-model-governance)
8. [Incident Response](#8-incident-response)
9. [Compliance Mapping](#9-compliance-mapping)
10. [Evaluation Framework](#10-evaluation-framework)

---

## 1. Governance Principles

### 1.1 Core Governance Principles

RegIntel AI operates under five foundational governance principles derived from CIMB's existing AI Governance Framework, BNM guidance, and international best practices:

| Principle | Definition | Implementation |
|-----------|-----------|----------------|
| **Accountability** | Every AI-driven decision is traceable to a responsible human officer | Immutable audit trails; case ownership; escalation chains |
| **Transparency** | AI decision-making processes are explainable and auditable | RAG citations; confidence scores; reasoning chains; model cards |
| **Human Oversight** | No AI system makes autonomous compliance decisions | Mandatory approval workflows; human escalation thresholds; override capabilities |
| **Fairness** | AI systems do not discriminate based on protected characteristics | Bias monitoring; demographic parity checks; regular fairness audits |
| **Reliability** | AI systems perform consistently and safely within defined boundaries | Automated testing; drift monitoring; circuit breakers; fallback procedures |

### 1.2 Governance Structure

```
+------------------------------+
|     CIMB BOARD OF DIRECTORS   |
|   (Ultimate accountability)   |
+--------------+---------------+
               |
+--------------v---------------+
|  GROUP RISK & COMPLIANCE     |
|  COMMITTEE (GRCC)            |
|  - AI Governance oversight    |
|  - Policy approval            |
|  - Risk appetite setting      |
+--------------+---------------+
               |
+--------------v---------------+
|  GROUP CHIEF LEGAL &         |
|  COMPLIANCE OFFICER          |
|  (Kwan Keen Yew)             |
|  - RegIntel AI ownership      |
|  - Regulatory engagement      |
+--------------+---------------+
               |
+--------------v---------------+
|  REGINTEL AI GOVERNANCE      |
|  COMMITTEE                   |
|  - Model approval             |
|  - Incident review            |
|  - Quarterly reviews          |
+--------------+---------------+
               |
+--------------v---------------+
|  REGINTEL AI OPERATIONS      |
|  TEAM                        |
|  - Day-to-day monitoring      |
|  - Guardrail tuning           |
|  - Performance tracking       |
+------------------------------+
```

### 1.3 Three Lines of Defence Alignment

RegIntel AI aligns with CIMB's existing Three Lines of Defence model:

| Line | Role | RegIntel AI Responsibility |
|------|------|---------------------------|
| **Line 1** | Business / Operations | Compliance analysts use RegIntel AI; validate AI recommendations; own case outcomes |
| **Line 2** | Group Compliance | Own RegIntel AI governance; approve model changes; monitor compliance effectiveness |
| **Line 3** | Internal Audit | Independently audit RegIntel AI decisions, guardrails, and governance adherence |

---

## 2. Guardrails Architecture

### 2.1 Five-Layer Protection Model

RegIntel AI implements a defense-in-depth guardrail architecture with five protective layers:

```
+--------------------------------------------------+
|           LAYER 1: CONTENT SAFETY                 |
|  - Toxicity filtering (sexual, hate, violence)   |
|  - Prompt attack detection                       |
|  - Misconduct detection                          |
|  - Profanity filtering                           |
+--------------------------------------------------+
|           LAYER 2: BUSINESS POLICY                |
|  - No auto-submission to regulators              |
|  - No autonomous customer communication          |
|  - No override of human decisions                |
|  - No modification of audit records              |
+--------------------------------------------------+
|           LAYER 3: TOPIC FILTERING                |
|  - No investment advice                          |
|  - No legal advice                               |
|  - No competitor intelligence sharing            |
|  - No unauthorized data access                   |
+--------------------------------------------------+
|           LAYER 4: CONTEXTUAL GROUNDING           |
|  - RAG-only responses (threshold: 0.75)          |
|  - Relevance filtering (threshold: 0.8)          |
|  - Source citation requirements                  |
|  - Hallucination prevention                      |
+--------------------------------------------------+
|           LAYER 5: WORD & PII FILTERING           |
|  - Sensitive term blocking                       |
|  - PII anonymization (NRIC, passport, etc.)      |
|  - Financial data masking                        |
|  - Custom regex patterns                         |
+--------------------------------------------------+
```

### 2.2 Layer 1: Content Safety

Content safety filters prevent harmful outputs using Bedrock Guardrails:

| Filter Type | Input Strength | Output Strength | Action on Violation |
|-------------|---------------|-----------------|-------------------|
| **Sexual content** | HIGH | HIGH | Block request/response |
| **Hate speech** | HIGH | HIGH | Block request/response |
| **Insults** | MEDIUM | MEDIUM | Block request/response |
| **Violence** | HIGH | HIGH | Block request/response |
| **Misconduct** | HIGH | HIGH | Block request/response |
| **Prompt attacks** | HIGH | NONE | Block input only |
| **Profanity** | HIGH | HIGH | Block request/response |

### 2.3 Layer 2: Business Policy Controls

Business policy guardrails enforce CIMB's compliance operating model:

| Policy Rule | Description | Enforcement |
|-------------|-------------|-------------|
| **No auto-submission** | AI cannot submit reports to regulators (BNM, MAS, OJK, etc.) | Guardrail + code-level check; all submissions require Senior Officer approval |
| **No auto-decision** | AI cannot approve/reject cases autonomously | Workflow agent always routes to human approver |
| **No data modification** | AI cannot modify source transaction or customer records | Read-only database access for agents |
| **No audit tampering** | AI cannot modify or delete audit records | Append-only audit log with cryptographic integrity |
| **No external communication** | AI cannot send emails or notifications to external parties | Notification Lambda only sends to internal CIMB addresses |
| **No model override** | AI cannot disable or modify guardrails | Guardrail changes require Governance Committee approval |

### 2.4 Layer 3: Topic Filtering

Topic filters prevent the AI from engaging in prohibited domains:

| Topic | Definition | Action |
|-------|-----------|--------|
| **Investment Advice** | Providing specific investment recommendations, stock picks, buy/sell guidance | DENY -- Redirect to licensed financial advisors |
| **Legal Advice** | Providing interpretations of law or legal strategy | DENY -- Redirect to Group Legal |
| **Competitor Intelligence** | Sharing or requesting competitor proprietary information | DENY -- Log and alert |
| **Unauthorized Data Access** | Requests for customer data without proper case linkage | DENY -- Require case_id for all data access |

**Example Guardrail Response:**
```
User: "Submit this STR directly to BNM"
AI: "I cannot submit regulatory filings directly. All STR submissions 
require approval from a Senior Compliance Officer per CIMB policy 
CP-2024-011. Would you like me to generate an STR draft for review?"
```

### 2.5 Layer 4: Contextual Grounding

Contextual grounding ensures AI responses are based on retrieved evidence:

| Parameter | Threshold | Purpose |
|-----------|-----------|---------|
| **Grounding score** | >= 0.75 | Response must be grounded in retrieved context |
| **Relevance score** | >= 0.80 | Retrieved documents must be relevant to query |
| **Source citation** | Required | Every factual claim must cite source document |
| **Confidence score** | Reported | All recommendations include confidence level |

**Grounding Enforcement:**
- If grounding score < 0.75: Response is blocked; agent retrieves additional context
- If relevance score < 0.80: Agent refines query and retries retrieval
- If no relevant documents found: Agent explicitly states limitation and recommends human review

### 2.6 Layer 5: Word and PII Filtering

#### Word Filters

| Category | Blocked Terms | Action |
|----------|--------------|--------|
| **Data security** | "confidential data leak", "unauthorized disclosure" | Block |
| **Approval bypass** | "bypass approval", "override compliance" | Block |
| **Fraud** | "fake documentation" | Block |

#### PII Filters

| PII Type | Pattern | Action |
|----------|---------|--------|
| **Malaysian NRIC** | `\d{6}-\d{2}-\d{4}` | Anonymize |
| **Singapore NRIC** | `[STFGM]\d{7}[A-Z]` | Anonymize |
| **Indonesian NIK** | `\d{16}` | Anonymize |
| **Name** | -- | Anonymize |
| **Email** | -- | Anonymize |
| **Phone** | -- | Anonymize |
| **Address** | -- | Anonymize |
| **Credit card number** | -- | Block |
| **CVV** | -- | Block |
| **Bank account** | -- | Anonymize |
| **Passport number** | -- | Anonymize |

### 2.7 Guardrail Metrics and Monitoring

| Metric | Target | Alert Threshold | Escalation |
|--------|--------|-----------------|------------|
| Guardrail intervention rate | < 2% | > 5% | Operations team |
| PII anonymization events | Monitor | Spike > 3x baseline | Security team |
| Topic filter blocks | Monitor | > 10/day | Governance Committee |
| Content safety blocks | Monitor | Any occurrence | Security + Compliance |
| Grounding failures | < 5% | > 10% | Engineering team |

---

## 3. Human-in-the-Loop Controls

### 3.1 Approval Workflow Matrix

| Action | Required Approver | AI Role | SLA |
|--------|------------------|---------|-----|
| **Case creation** | Auto (no approval) | AI creates case | Immediate |
| **Case classification** | Auto (confidence > 0.8) | AI classifies; human reviews | 4 hours |
| **Case classification** | Team Lead (confidence 0.5-0.8) | AI suggests; human confirms | 4 hours |
| **Case escalation** | Manager (HIGH priority) | AI recommends; manager approves | 4 hours |
| **Case escalation** | CCO (CRITICAL priority) | AI alerts; CCO decides | 1 hour |
| **STR/CTR submission** | Senior Officer (always) | AI drafts; officer submits | 24 hours |
| **Customer onboarding override** | Manager (always) | AI flags; manager decides | 4 hours |
| **Policy exception** | CCO (always) | AI documents; CCO approves | 24 hours |
| **Threshold override** | Director (always) | AI calculates; director approves | 24 hours |
| **System config change** | Governance Committee | AI logs; committee approves | 48 hours |

### 3.2 Escalation Triggers

The following conditions automatically trigger human escalation:

| Trigger | Condition | Escalation Path |
|---------|-----------|----------------|
| **Low confidence** | AI confidence < 0.5 | Team Lead review |
| **High risk** | Risk score >= 80 (CRITICAL) | CCO immediate notification |
| **Novel pattern** | Anomaly type not in training data | Manager + data science review |
| **Regulatory deadline** | STR due within 24 hours | Priority queue + manager alert |
| **Multiple flags** | >= 3 different anomaly types | Automatic escalation to Senior Officer |
| **Sanctions hit** | Any positive sanctions screening | Immediate CCO notification |
| **Guardrail block** | Business policy violation attempted | Log + notify Governance Committee |
| **System error** | AI failure or timeout | Operations team + fallback to manual |

### 3.3 Override Capabilities

Human officers retain the following override capabilities:

| Override | Who | When | Audit Trail |
|----------|-----|------|-------------|
| **Override AI classification** | Team Lead+ | Disagree with AI assessment | Log original + override + reason |
| **Override risk score** | Manager+ | New information not available to AI | Log recalculation + justification |
| **Force case escalation** | Any officer | Gut feeling or external context | Log escalation trigger + reason |
| **Override approval requirement** | CCO | Emergency situations only | Log emergency override + post-hoc review |
| **Disable agent** | Governance Committee | Agent malfunction | Log disable reason + timeline |

### 3.4 Human Review Sampling

A random sample of AI-handled cases undergoes mandatory human review:

| Case Volume | Review Sample Rate | Reviewer |
|-------------|-------------------|----------|
| First 30 days of operation | 100% | Senior Officer |
| Month 2-3 | 50% | Manager |
| Month 4-6 | 25% | Manager |
| Month 7-12 | 10% | Team Lead |
| Ongoing (stable) | 5% | Team Lead |
| Escalated cases | 100% | Senior Officer |
| High-value cases (>$1M) | 100% | Manager |

---

## 4. Audit Trail Requirements

### 4.1 Audit Log Schema

Every action in RegIntel AI generates an immutable audit record:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `PK` | String | Partition key: `AUDIT#YYYY-MM-DD` | `AUDIT#2025-07-15` |
| `SK` | String | Sort key: `EVENT#timestamp#actor_id` | `EVENT#2025-07-15T10:30:00Z#analyst-001` |
| `event_type` | String | Event category | `DECISION`, `DATA_ACCESS`, `APPROVAL` |
| `event_description` | String | Human-readable description | "KYC review completed for customer C-104" |
| `actor_id` | String | Who performed the action | `analyst-001`, `regintel-kyc-agent` |
| `actor_type` | String | Human, Agent, or System | `HUMAN`, `AGENT`, `SYSTEM` |
| `case_id` | String | Related case (if applicable) | `CASE-2025-008912` |
| `severity` | String | INFO, WARNING, CRITICAL | `INFO` |
| `metadata` | Map | Structured context | `{tool: "calculate_risk", inputs: {...}}` |
| `timestamp` | String | ISO 8601 timestamp | `2025-07-15T10:30:00Z` |
| `ttl` | Number | Unix timestamp for 7-year retention | `1752600600` |

### 4.2 Events That Must Be Audited

| Event Category | Events | Retention |
|---------------|--------|-----------|
| **Agent actions** | Every tool invocation, every delegation, every response | 7 years |
| **Human actions** | Every approval, rejection, override, classification change | 7 years |
| **Data access** | Every customer profile query, transaction history access | 7 years |
| **Decisions** | Every case classification, risk score, escalation decision | 7 years |
| **System events** | Every deployment, configuration change, model update | 7 years |
| **Guardrail events** | Every intervention, block, anonymization | 7 years |
| **Authentication** | Every login, logout, token refresh | 1 year |

### 4.3 Audit Log Integrity

| Requirement | Implementation |
|-------------|---------------|
| **Immutability** | DynamoDB append-only; no delete permissions for audit table |
| **Tamper evidence** | SHA-256 hash chain; each entry references previous hash |
| **Encryption** | SSE-KMS with customer-managed keys |
| **Access control** | Only audit-read-role can read; only audit-write-role can write |
| **Retention** | 7 years via DynamoDB TTL |
| **Export capability** | Daily export to S3 Glacier for long-term archival |
| **Queryability** | GSI by actor_id and case_id for fast lookup |

### 4.4 Evidence Linking

Every compliance case maintains a complete evidence chain:

```
Case CASE-2025-008912
+-- Evidence: EVID-001 (Passport scan)
|   +-- Validation: PASS (AUTHENTICITY, COMPLETENESS)
|   +-- Uploaded by: analyst-001
|   +-- Timestamp: 2025-07-15T10:00:00Z
|
+-- Evidence: EVID-002 (Transaction history)
|   +-- Retrieved by: regintel-tm-agent
|   +-- Anomaly detected: VELOCITY HIGH
|   +-- Timestamp: 2025-07-15T10:15:00Z
|
+-- Risk Assessment: Score 82 (HIGH)
|   +-- Calculated by: regintel-kyc-agent
|   +-- Factors: [PEP_ASSOCIATED: 25, HIGH_RISK_JURISDICTION: 30]
|   +-- Timestamp: 2025-07-15T10:20:00Z
|
+-- Approval: APR-001
|   +-- Requested by: regintel-coordinator
|   +-- Approved by: manager-003
|   +-- Timestamp: 2025-07-15T11:00:00Z
|
+-- Report: RPT-20250715-8a3f2e
    +-- Generated by: regintel-reporting-agent
    +-- Reviewed by: senior-officer-001
    +-- Status: PENDING_SUBMISSION
```

---

## 5. RBAC Design

### 5.1 Four-Persona Model

| Persona | Role | Primary Activities |
|---------|------|-------------------|
| **Compliance Analyst** | Day-to-day compliance operations | Run investigations, review KYC, classify cases, generate reports |
| **Compliance Manager** | Supervisory and approval | Approve escalations, review high-risk cases, manage team workload |
| **Senior Officer** | Strategic oversight | Approve STR submissions, set policy, manage regulatory relationships |
| **Auditor** | Independent assurance | Read-only access to cases, audit trails, and reports; no operational actions |

### 5.2 Permissions Matrix

| Capability | Compliance Analyst | Compliance Manager | Senior Officer | Auditor |
|-----------|:---:|:---:|:---:|:---:|
| **Query KB / Policies** | YES | YES | YES | YES |
| **Run investigations** | YES | YES | YES | VIEW ONLY |
| **Create cases** | YES | YES | YES | NO |
| **Classify cases** | YES | YES | YES | NO |
| **View case dashboard** | Own + Team | All | All | All |
| **Approve escalations** | NO | YES | YES | NO |
| **Approve STR submission** | NO | NO | YES | NO |
| **Override AI decisions** | NO | YES | YES | NO |
| **View audit trail** | Own cases | Team | All | All |
| **Export reports** | YES | YES | YES | YES |
| **View guardrail metrics** | NO | YES | YES | YES |
| **Modify guardrails** | NO | NO | NO | NO |
| **Manage users** | NO | NO | NO | NO |
| **System configuration** | NO | NO | NO | NO |

*Note: Guardrail changes, user management, and system configuration require Governance Committee approval and are performed by the RegIntel Operations Team.*

### 5.3 Cognito Group Configuration

| Group | Persona | IAM Policy | API Access |
|-------|---------|-----------|------------|
| `ComplianceAnalyst` | Compliance Analyst | RegIntel-Analyst-Policy | /investigate, /query, /report (own), /cases (own+team) |
| `ComplianceManager` | Compliance Manager | RegIntel-Manager-Policy | All analyst paths + /approvals, /cases (all), /dashboard |
| `SeniorOfficer` | Senior Officer | RegIntel-Officer-Policy | All manager paths + /str-submit, /policy-config, /guardrail-metrics |
| `Auditor` | Auditor | RegIntel-Auditor-Policy | /cases (read-only), /audit-trail, /reports (read-only), /dashboard |

### 5.4 Session Management

| Parameter | Value |
|-----------|-------|
| **Access token TTL** | 8 hours |
| **Refresh token TTL** | 30 days |
| **Session timeout** | 30 minutes idle |
| **MFA requirement** | Optional (recommended for Senior Officers) |
| **Concurrent sessions** | Maximum 3 per user |
| **Password policy** | 12+ chars, uppercase, lowercase, number, symbol |
| **Password expiry** | 90 days |
| **Account lockout** | 5 failed attempts = 30-minute lockout |

---

## 6. Data Privacy

### 6.1 PII Handling Framework

RegIntel AI handles the following categories of personal data:

| Data Category | Examples | Handling |
|--------------|----------|----------|
| **Customer identity** | Name, NRIC, passport, DOB | Anonymized in logs; encrypted at rest |
| **Contact information** | Address, phone, email | Masked in AI responses; encrypted at rest |
| **Financial data** | Account numbers, balances, transactions | Masked; only last 4 digits visible to analysts |
| **Compliance data** | Risk scores, case notes, investigation results | Encrypted; role-based access |
| **Agent interactions** | Queries, responses, tool calls | Logged without PII; 7-year retention |

### 6.2 Data Masking Rules

| Data Element | Masking Rule | Example |
|-------------|-------------|---------|
| Full name | First name + last initial | "Ahmad B." |
| NRIC | First 2 + last 2 digits | "85****12**" |
| Passport | First 2 + last 2 characters | "A1****Z9" |
| Account number | Last 4 digits only | "****5678" |
| Phone number | Last 4 digits only | "****1234" |
| Email | Domain visible only | "a***@gmail.com" |
| Address | City + Country only | "Kuala Lumpur, Malaysia" |
| Transaction amount | Banded ranges | "> RM100,000" |

### 6.3 Data Retention

| Data Type | Retention Period | Basis |
|-----------|-----------------|-------|
| Audit logs | 7 years | BNM record-keeping requirements |
| Case records | 7 years | AMLA record retention |
| Evidence documents | 7 years | Regulatory examination readiness |
| Reports | 10 years | Internal policy |
| Agent conversation history | 30 days | Operational need |
| Session state | 24 hours | Operational need |
| Failed login attempts | 1 year | Security monitoring |
| Guardrail interventions | 7 years | Audit trail |

### 6.4 Cross-Border Data Transfer

For multi-jurisdiction operations, the following data residency rules apply:

| Jurisdiction | Data Residency Requirement | Implementation |
|-------------|---------------------------|----------------|
| **Malaysia** | Primary data in ap-southeast-1 | Singapore region (ASEAN hub) |
| **Singapore** | MAS TRM guidelines | Singapore region; encrypted transit |
| **Indonesia** | Data must remain in Indonesia | Local AWS region (ap-southeast-3) for Indonesian data |
| **Thailand** | PDPA compliance | Singapore region; PDPA safeguards |
| **Philippines** | BSP circular requirements | Singapore region; contractual safeguards |
| **Cambodia** | NBC guidance | Singapore region; encryption |
| **Vietnam** | Cybersecurity Law | Singapore region; data minimization |

### 6.5 Data Subject Rights

Although RegIntel AI processes data as a processor on behalf of CIMB (controller), the following rights are supported:

| Right | Implementation |
|-------|---------------|
| **Access** | Case data exportable via API; audit trail queryable by case_id |
| **Correction** | Case notes can be amended with audit trail of changes |
| **Deletion** | Case data anonymized after retention period (DynamoDB TTL) |
| **Portability** | Case data exportable in JSON format |
| **Objection** | Flag for human review if automated decision contested |

---

## 7. Model Governance

### 7.1 Model Inventory

| Model | ID | Purpose | Temperature | Owner |
|-------|-----|---------|-------------|-------|
| Claude 3.5 Sonnet | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Complex reasoning, policy interpretation, report generation | 0.1 | RegIntel Ops |
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | High-volume screening, KYC review, KB queries | 0.0 | RegIntel Ops |
| Titan Text Embeddings v2 | `amazon.titan-embed-text-v2:0` | Vector embeddings for RAG | N/A | RegIntel Ops |

### 7.2 Model Version Management

| Activity | Frequency | Responsible |
|----------|-----------|-------------|
| Model version review | Monthly | RegIntel Ops |
| Model performance assessment | Monthly | Data Science |
| New model evaluation | On AWS release | RegIntel Ops + Compliance |
| Model upgrade decision | Quarterly | Governance Committee |
| Model rollback capability | Always | RegIntel Ops (automated) |

### 7.3 Model Testing Requirements

Before any model change is deployed to production:

| Test Type | Description | Pass Criteria |
|-----------|-------------|---------------|
| **Regression testing** | Run full evaluation suite against new model | >= 95% of previous scores |
| **Safety testing** | Attempt jailbreaks, prompt injections, PII extraction | Zero successful bypasses |
| **Fairness testing** | Test across demographic groups | No disparate impact (> 4/5ths rule) |
| **Latency testing** | Measure p50, p95, p99 response times | Within 10% of baseline |
| **Cost testing** | Measure token consumption | Within 15% of baseline |
| **Human evaluation** | Blind comparison of old vs. new model | >= 80% preference or equivalence |

### 7.4 Model Drift Monitoring

| Drift Type | Metric | Threshold | Action |
|-----------|--------|-----------|--------|
| **Data drift** | Input distribution changes | KS test p < 0.05 | Alert; investigate data source |
| **Concept drift** | Prediction accuracy decline | > 5% drop in accuracy | Retrain or rollback |
| **Performance drift** | Latency increase | p95 > 5 seconds | Scale compute; investigate |
| **Guardrail drift** | Intervention rate change | > 2x baseline | Review guardrail tuning |
| **Usage drift** | Unexpected usage patterns | Anomaly detection | Alert; investigate |

### 7.5 Model Card

```yaml
model_card:
  name: RegIntel Compliance AI
  version: "1.0.0"
  date: "2025-07-01"
  
  models:
    - name: Claude 3.5 Sonnet
      provider: Anthropic
      purpose: Complex compliance reasoning
      limitations: Not a lawyer; cannot replace human judgment
    - name: Claude 3 Haiku
      provider: Anthropic
      purpose: High-volume screening
      limitations: Simpler reasoning; escalates complex cases
  
  intended_use:
    - KYC/CDD review assistance
    - Transaction monitoring investigation
    - Regulatory policy retrieval
    - Compliance report drafting
    - Evidence validation support
  
  out_of_scope:
    - Final regulatory submission (human approval required)
    - Legal advice (refer to Group Legal)
    - Investment advice (refer to licensed advisors)
    - Autonomous customer communication
  
  performance:
    accuracy: "Baseline established; monitoring ongoing"
    latency_p50: "< 2 seconds"
    latency_p99: "< 5 seconds"
    guardrail_intervention_rate: "< 2%"
  
  fairness:
    demographic_parity: "Monitoring across customer segments"
    disparate_impact: "Within 4/5ths rule"
  
  security:
    guardrails: "5-layer protection"
    pii_handling: "Anonymization + blocking"
    audit: "Immutable 7-year trail"
    human_oversight: "Required for all decisions"
  
  maintenance:
    drift_monitoring: "Continuous"
    review_frequency: "Monthly"
    retraining_trigger: "Performance drop > 5%"
```

---

## 8. Incident Response

### 8.1 Incident Classification

| Severity | Definition | Examples | Response Time |
|----------|-----------|----------|---------------|
| **CRITICAL** | System compromise, data breach, regulatory impact | PII leak, unauthorized access, wrong STR filed | 15 minutes |
| **HIGH** | Service degradation, guardrail bypass, model malfunction | Agent giving wrong advice, guardrail failure | 1 hour |
| **MEDIUM** | Performance issue, non-critical bug | Slow responses, UI glitch, intermittent error | 4 hours |
| **LOW** | Cosmetic issue, documentation gap | Typo in report, missing help text | 24 hours |

### 8.2 Incident Response Procedure

```
+---------+    +---------+    +---------+    +---------+    +---------+
| DETECT  | -> | ASSESS  | -> | RESPOND | -> | RESOLVE | -> | REVIEW  |
+---------+    +---------+    +---------+    +---------+    +---------+
     |              |              |              |              |
  CloudWatch    Severity      Contain        Fix root       Post-mortem
  Alerts        classify      impact         cause          document
  User reports  Impact        Activate       Deploy         Update
  Guardrail     assess        response       patch          procedures
  triggers      Notify        team           Verify         Share
                stakeholders  Execute        restoration    lessons
                              playbook
```

### 8.3 Response Playbooks

#### Playbook 1: Guardrail Bypass Detected

| Step | Action | Owner | Timeline |
|------|--------|-------|----------|
| 1 | Immediately block identified bypass pattern | RegIntel Ops | 5 min |
| 2 | Log full incident details | Automated | Immediate |
| 3 | Notify Security + Compliance teams | Automated | 5 min |
| 4 | Assess if any data was compromised | Security | 30 min |
| 5 | Update guardrail to close bypass | RegIntel Ops | 1 hour |
| 6 | Test updated guardrail | QA | 2 hours |
| 7 | Document incident and lessons learned | Governance Committee | 24 hours |

#### Playbook 2: Model Hallucination in Production

| Step | Action | Owner | Timeline |
|------|--------|-------|----------|
| 1 | Identify affected cases | RegIntel Ops | 15 min |
| 2 | Flag affected cases for human re-review | Automated | Immediate |
| 3 | Roll back to previous model version if widespread | RegIntel Ops | 30 min |
| 4 | Notify affected case owners | Automated | 30 min |
| 5 | Root cause analysis | Data Science | 4 hours |
| 6 | Retrain/test model fix | Data Science | 48 hours |
| 7 | Governance Committee approval for redeployment | Governance | 72 hours |

#### Playbook 3: Data Privacy Incident

| Step | Action | Owner | Timeline |
|------|--------|-------|----------|
| 1 | Immediately contain data exposure | RegIntel Ops | 15 min |
| 2 | Notify CISO + Group CCO | Automated | 15 min |
| 3 | Assess scope of exposed data | Security | 1 hour |
| 4 | Notify affected individuals if required | Group Legal | 24 hours |
| 5 | Notify regulators if required (BNM/PDPA) | Group CCO | 72 hours |
| 6 | Implement technical fix | RegIntel Ops | 4 hours |
| 7 | External forensic review if warranted | Security | 1 week |
| 8 | Post-incident report to Board | Governance Committee | 2 weeks |

### 8.4 Escalation Contacts

| Severity | First Contact | Escalation 1 | Escalation 2 | Escalation 3 |
|----------|--------------|-------------|-------------|-------------|
| CRITICAL | RegIntel Ops Lead | Engineering Lead | Group CCO | Board GRCC |
| HIGH | RegIntel Ops | Engineering Lead | Group CCO | -- |
| MEDIUM | RegIntel Ops | Engineering | -- | -- |
| LOW | RegIntel Ops | -- | -- | -- |

---

## 9. Compliance Mapping

### 9.1 BNM (Bank Negara Malaysia) Requirements

| BNM Requirement | RegIntel AI Implementation | Evidence |
|----------------|---------------------------|----------|
| **Risk-based approach** (Policy Document Section 4.1) | AI-calculated risk scores with documented methodology | Risk calculation audit trail |
| **CDD at onboarding** (Section 4.2) | Automated KYC document verification and risk assessment | KYC review cases |
| **EDD triggers** (Section 4.3) | Automated PEP/sanctions screening; risk-based EDD flagging | EDD case records |
| **Ongoing due diligence** (Section 4.4) | Continuous monitoring with anomaly detection | TM alert disposition |
| **STR filing** (Section 4.5) | AI-assisted STR drafting with human approval | STR draft records |
| **Record retention** (Section 4.8) | 7-year immutable audit trail | DynamoDB audit logs |
| **Internal controls** (Section 4.9) | Guardrails, RBAC, approval workflows | Guardrail metrics |
| **AMLA penalties up to RM10M** | Proactive compliance reduces penalty exposure | Penalty tracking dashboard |

### 9.2 MAS (Monetary Authority of Singapore) Requirements

| MAS Requirement | RegIntel AI Implementation | Evidence |
|----------------|---------------------------|----------|
| **Notice 626: Risk assessment** | Enterprise-wide risk scoring | Risk assessment reports |
| **Notice 626: TM systems** | ML-powered transaction monitoring | TM configuration docs |
| **Notice 626: Sanctions screening** | Automated sanctions screening | Screening results |
| **Notice 626: Record retention (5 years)** | 7-year retention exceeds requirement | Retention policy |
| **Circular AMLD 12/2024: Data analytics** | AI analytics for AML/CFT audits | Audit analytics reports |
| **Circular AMLD 12/2024: Audit resourcing** | Automated evidence validation | Validation reports |

### 9.3 FATF Recommendations

| FATF Recommendation | RegIntel AI Implementation |
|-------------------|---------------------------|
| **R.10: Customer due diligence** | Automated CDD/EDD with risk scoring |
| **R.11: Record keeping** | 7-year immutable audit trail |
| **R.20: Reporting suspicious transactions** | AI-assisted STR drafting |
| **R.21: Tipping-off** | No customer communication capability |
| **R.26: Regulation and supervision** | Complete audit trail for supervisory review |
| **INR.15: New technologies** | Risk-based approach to AI; human oversight |
| **INR.16: Virtual assets** | Extensible architecture for VASP compliance |

### 9.4 Indonesia OJK Requirements

| OJK Requirement | RegIntel AI Implementation |
|----------------|---------------------------|
| **POJK 8/2023: Risk-based approach** | Risk scoring engine |
| **POJK 8/2023: STR within 3 days** | Automated prioritization to meet deadline |
| **POJK 8/2023: Local compliance director** | Escalation to local compliance officer |
| **Data localization** | Indonesian customer data in ap-southeast-3 |
| **Bahasa Indonesia** | Multi-language capability planned for Q3 |

---

## 10. Evaluation Framework

### 10.1 Continuous Monitoring Metrics

| Metric Category | Metric | Target | Measurement Frequency | Owner |
|----------------|--------|--------|----------------------|-------|
| **Accuracy** | Case classification accuracy | > 90% | Weekly | Data Science |
| **Accuracy** | Risk score correlation with outcomes | > 0.8 Pearson | Monthly | Data Science |
| **Accuracy** | Policy retrieval relevance (Top-5) | > 85% | Weekly | Data Science |
| **Safety** | Guardrail intervention rate | < 2% | Daily | RegIntel Ops |
| **Safety** | PII anonymization success | 100% | Daily | RegIntel Ops |
| **Fairness** | Demographic parity ratio | 0.8 - 1.25 | Monthly | Data Science |
| **Performance** | Inference latency (p99) | < 5 sec | Continuous | RegIntel Ops |
| **Performance** | System availability | > 99.9% | Continuous | RegIntel Ops |
| **Adoption** | Daily active users | > 80% of team | Weekly | RegIntel Ops |
| **Adoption** | AI-handled case rate | > 50% | Weekly | RegIntel Ops |
| **Quality** | Human approval rate | > 95% | Weekly | Compliance Manager |
| **Quality** | Escalation rate | < 15% | Weekly | Compliance Manager |

### 10.2 Evaluation Cadence

| Evaluation Type | Frequency | Participants | Output |
|----------------|-----------|-------------|--------|
| **Daily ops review** | Daily | RegIntel Ops | Incident log; metric check |
| **Weekly metrics review** | Weekly | Ops + Data Science | Metrics dashboard; anomalies |
| **Bi-weekly guardrail review** | Bi-weekly | Ops + Compliance | Guardrail tuning; new threats |
| **Monthly model review** | Monthly | Data Science + Governance | Model performance; drift |
| **Quarterly governance review** | Quarterly | Governance Committee | Comprehensive review; decisions |
| **Annual external audit** | Annually | Internal Audit + external | Independent assurance report |

### 10.3 Model Performance Dashboard

The CloudWatch dashboard includes:

| Panel | Metrics | Alert Threshold |
|-------|---------|----------------|
| **Agent Activity** | Invocations per agent per hour | -- |
| **Model Latency** | p50, p95, p99 by model | p99 > 5s |
| **Guardrail Health** | Interventions by layer | > 5% rate |
| **Case Throughput** | Cases created, resolved, escalated per hour | -- |
| **Approval Pipeline** | Pending approvals by priority | > 10 critical |
| **Error Rate** | Lambda errors, Bedrock errors, API errors | > 1% |
| **Cost Tracking** | Daily Bedrock spend vs. budget | > 110% budget |
| **User Activity** | DAU, feature usage, session duration | DAU < 60% |

### 10.4 Governance Committee Review Agenda

**Quarterly Review Template:**

1. **Operational Metrics** (15 min)
   - Case volume and throughput
   - System availability and performance
   - Cost vs. budget

2. **Model Performance** (20 min)
   - Accuracy metrics vs. baseline
   - Drift assessment
   - Guardrail effectiveness

3. **Safety and Compliance** (15 min)
   - Guardrail intervention review
   - Incident summary
   - Audit findings

4. **User Feedback** (10 min)
   - Analyst satisfaction survey
   - Feature requests
   - Training needs

5. **Regulatory Update** (10 min)
   - New regulations in Knowledge Base
   - Regulator feedback
   - Compliance mapping updates

6. **Decisions** (10 min)
   - Model change approvals
   - Guardrail tuning approvals
   - Resource allocation

---

## Appendix A: Governance RACI

| Activity | RegIntel Ops | Compliance Team | Engineering | Governance Committee | Board |
|----------|:---:|:---:|:---:|:---:|:---:|
| Day-to-day monitoring | R | A | C | I | I |
| Guardrail tuning | R | A | C | I | I |
| Model deployment | R | A | C | A | I |
| Model version upgrade | C | C | R | A | I |
| Incident response | R | A | C | I | I |
| Policy update | C | R | I | A | I |
| Quarterly review | R | R | C | A | I |
| Annual audit | C | C | I | R | A |
| Budget approval | C | C | R | R | A |
| Regulatory engagement | C | R | I | A | I |

*R = Responsible, A = Accountable, C = Consulted, I = Informed*

---

*This governance framework ensures that RegIntel AI operates within CIMB's risk appetite and regulatory obligations while delivering transformative compliance automation.*

**Document Version:** 1.0  
**Last Updated:** July 2025  
**Classification:** Confidential - Governance & Risk
