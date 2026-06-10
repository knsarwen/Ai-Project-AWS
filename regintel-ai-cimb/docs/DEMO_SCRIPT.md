# RegIntel AI: Demo Walkthrough Script

## Complete Demo Script for CIMB Bank Berhad Stakeholders

**Document Classification:** Internal - Sales & Demonstration  
**Version:** 1.0  
**Date:** July 2025  
**Audience:** CIMB Board Members, Group CCO, Group CRO, Compliance Technology Team  
**Estimated Duration:** 45-60 minutes  

---

## Table of Contents

1. [Demo Setup](#1-demo-setup)
2. [Demo 1: KB Assistant](#2-demo-1-kb-assistant)
3. [Demo 2: Investigation](#3-demo-2-investigation)
4. [Demo 3: Report Draft](#4-demo-3-report-draft)
5. [Demo 4: Guardrail](#5-demo-4-guardrail)
6. [Demo 5: Case Dashboard](#6-demo-5-case-dashboard)
7. [Demo 6: Audit Trail](#7-demo-6-audit-trail)
8. [Talking Points](#8-talking-points)
9. [FAQ](#9-faq)

---

## 1. Demo Setup

### 1.1 Prerequisites

| Requirement | Status | Notes |
|-------------|--------|-------|
| RegIntel AI platform deployed | Required | Production or pre-production environment |
| Demo data loaded | Required | 50+ synthetic cases; 10+ sample customers |
| BNM regulations ingested | Required | At least AML/CFT Policy Document |
| MAS regulations ingested | Recommended | Notice 626 |
| User accounts created | Required | 4 personas configured |
| Browser (Chrome/Edge) | Required | Latest version |
| VPN access | If required | For internal CIMB network |
| Projector/screen sharing | Required | For audience viewing |
| Backup slides | Recommended | In case of technical issues |

### 1.2 Demo Environment

```
URL: https://regintel-cimb.internal.cimb.com
Login: demo-analyst@regintel.cimb
Password: [Provided separately]
MFA: Authenticator app configured
```

### 1.3 Demo Data

| Entity | ID | Description |
|--------|-----|-------------|
| Customer 1 | C-104 | Corporate customer; medium risk; expired board resolution |
| Customer 2 | C-205 | Individual; velocity anomaly; 3.5x baseline |
| Customer 3 | C-301 | PEP; high-risk jurisdiction; EDD trigger |
| Customer 4 | C-412 | SME; structuring pattern; 9 transactions below threshold |
| Case 1 | CASE-2025-008912 | KYC review; missing POA; expired docs |
| Case 2 | CASE-2025-008913 | TM investigation; velocity + structuring |
| Case 3 | CASE-2025-008914 | PEP onboarding; EDD required |
| Case 4 | CASE-2025-008915 | Sanctions screening hit; false positive |

### 1.4 Demo Script Legend

**[Narrator]** -- What the presenter says  
**[Action]** -- What the presenter does on screen  
**[Expected]** -- What the audience sees on screen  
**[Talking Point]** -- Key message to emphasize  

---

## 2. Demo 1: KB Assistant

### Scenario: "What evidence is required for EDD?"

**Duration:** 5 minutes  
**Objective:** Demonstrate natural language policy retrieval with regulatory citations  

---

**[Narrator]**  
"Let me start by showing you how RegIntel AI transforms the way compliance officers access regulatory knowledge. Currently, when an analyst needs to know what evidence is required for Enhanced Due Diligence, they might spend 30-45 minutes searching through BNM policy documents, MAS notices, and internal procedures. With RegIntel AI, this takes seconds."

**[Action]**  
Click on "KB Assistant" in the left navigation menu.

**[Expected]**  
KB Assistant chat interface loads with welcome message: "Hello, I'm your compliance knowledge assistant. Ask me anything about regulations, policies, or procedures."

**[Narrator]**  
"I'll ask a typical question that a compliance analyst faces daily."

**[Action]**  
Type in the chat box: `What evidence is required for Enhanced Due Diligence on a PEP?`

**[Expected]**  
After 2-3 seconds, the AI responds with:

```
Based on BNM Policy Document on AML/CFT (Section 4.3) and MAS Notice 626 (Section 6),
here is the evidence required for Enhanced Due Diligence on a Politically Exposed Person:

1. **Identity Verification**
   - Certified copy of passport or national identity card
   - Proof of address (utility bill, bank statement within 3 months)
   
2. **Source of Wealth Declaration**
   - Detailed statement of source of funds and wealth
   - Supporting documentation (tax returns, employment records, business ownership)
   
3. **PEP Screening**
   - Screening against PEP databases (UN, national lists)
   - Family member and close associate screening
   
4. **Ongoing Monitoring Plan**
   - Enhanced transaction monitoring configuration
   - Review frequency: Every 3 months (HIGH risk)
   
5. **Senior Management Approval**
   - Signed approval from Compliance Manager or above
   
Source: BNM Policy Document Section 4.3 (effective 6 Feb 2024)
        MAS Notice 626 Section 6 (updated Jun 2025)
        CIMB Internal Policy CP-2024-011
```

**[Narrator]**  
"Notice three critical things. First, the answer is comprehensive and structured. Second, it cites the exact regulatory sources -- BNM Policy Document Section 4.3 and MAS Notice 626 Section 6. The analyst can verify this immediately. Third, it also references CIMB's internal policy CP-2024-011, showing integration of external regulations with internal procedures."

**[Talking Point]**  
"This single query would have taken a senior analyst 30-45 minutes of manual research. RegIntel AI delivers it in 3 seconds with full citations. Scale this across 1,650 compliance staff and the productivity impact is transformative."

**[Action]**  
Click on the source citation link "BNM Policy Document Section 4.3" to show the original document.

**[Expected]**  
The original BNM policy document opens, scrolled to Section 4.3, with the relevant text highlighted.

**[Narrator]**  
"The analyst can click through to the original document for verification. This ensures complete transparency and auditability -- every recommendation can be traced back to its regulatory source."

---

## 3. Demo 2: Investigation

### Scenario: "Investigate customer C-104"

**Duration:** 10 minutes  
**Objective:** Demonstrate end-to-end autonomous investigation with multi-agent collaboration  

---

**[Narrator]**  
"Now let me show you the heart of RegIntel AI -- the autonomous investigation capability. A compliance analyst receives an alert about customer C-104. Instead of manually pulling data from five different systems, the analyst simply asks RegIntel AI to investigate."

**[Action]**  
Click on "New Investigation" button.

**[Expected]**  
Investigation interface loads with a text input field.

**[Action]**  
Type: `Investigate customer C-104 for KYC review`

**[Expected]**  
The Compliance Coordinator agent activates and displays its reasoning:

```
Compliance Coordinator analyzing request...
- Intent: KYC review investigation
- Customer: C-104
- Delegating to: KYC Review Agent
```

The KYC Review Agent then executes its workflow, showing each step:

```
Step 1/4: Retrieving customer profile...
Step 2/4: Checking KYC documents...
Step 3/4: Calculating risk score...
Step 4/4: Validating findings...
```

**[Narrator]**  
"Watch as the Compliance Coordinator decomposes the request and delegates to the KYC Review Agent. The agent is now executing its standard workflow -- retrieving the customer profile, checking documents, calculating risk, and validating findings."

**[Expected]**  
After 5-8 seconds, the full investigation result appears:

```
+--------------------------------------------------+
|         KYC REVIEW REPORT: Customer C-104         |
+--------------------------------------------------+

CUSTOMER PROFILE
  Customer ID:    C-104
  Type:           CORPORATE
  Jurisdiction:   Singapore
  KYC Status:     PENDING_ENHANCED
  Risk Rating:    MEDIUM-HIGH

DOCUMENT STATUS
  Document                    Status      Expiry
  -------------------------- ---------- ----------
  Passport                    VALID      2027-03-15
  National ID                 VALID      2028-01-01
  Proof of Address            MISSING    --
  Incorporation Certificate   VALID      --
  Board Resolution            EXPIRED    2024-12-31
  Beneficial Ownership        PENDING    --

SUMMARY
  Total Required:  6
  Valid:           2
  Missing:         1
  Expired:         1
  Pending Review:  1

RISK ASSESSMENT
  Score:           65/100
  Rating:          MEDIUM-HIGH
  EDD Required:    YES
  Review Frequency: Every 3 months

RECOMMENDATIONS
  1. Request missing: Proof of Address
  2. Request updated: Board Resolution
  3. Complete beneficial ownership review
  4. Escalate to Enhanced Due Diligence

CASE CREATED: CASE-2025-008912
  Priority: HIGH
  Assigned: AUTO_ASSIGNED
  Due: 2025-07-22
```

**[Narrator]**  
"In under 10 seconds, RegIntel AI has completed what would typically take an analyst 45 minutes. It has:

1. Retrieved the full customer profile
2. Checked all six required KYC documents
3. Identified one missing document, one expired document, and one pending review
4. Calculated a risk score of 65 -- MEDIUM-HIGH
5. Recommended Enhanced Due Diligence
6. Automatically created case CASE-2025-008912 with HIGH priority

The analyst now has a complete, structured report with specific action items."

**[Talking Point]**  
"This is not just faster -- it's more thorough. How many times has an analyst missed an expired document because they were checking five different systems? RegIntel AI never misses. Every document is checked. Every requirement is validated."

**[Action]**  
Click on "View Case" button to show the created case in the case management system.

**[Expected]**  
Case dashboard opens showing CASE-2025-008912 with full details, timeline, and evidence links.

**[Narrator]**  
"The case is now in our workflow system with a complete audit trail. Every step the AI took -- every document checked, every risk factor considered -- is logged immutably."

---

## 4. Demo 3: Report Draft

### Scenario: "Generate regulatory report draft"

**Duration:** 7 minutes  
**Objective:** Demonstrate AI-generated compliance report with human review workflow  

---

**[Narrator]**  
"One of the most time-consuming tasks for compliance teams is preparing regulatory reports. An STR -- Suspicious Transaction Report -- can take 2-22 hours to prepare. Let me show how RegIntel AI handles this."

**[Action]**  
Navigate to case CASE-2025-008913 (pre-created TM investigation case).

**[Expected]**  
Case detail page shows:
- Customer: C-205
- Type: AML_INVESTIGATION
- Status: PENDING_REPORT
- Risk Score: 82 (HIGH)
- Anomalies: VELOCITY HIGH, GEOGRAPHIC HIGH

**[Narrator]**  
"This is a transaction monitoring case for customer C-205. The AI has already investigated and found velocity and geographic anomalies. Now the analyst needs to prepare an STR."

**[Action]**  
Click "Generate STR Draft" button.

**[Expected]**  
A loading indicator appears with text: "Reporting Agent is drafting STR... Retrieving case details... Analyzing transaction patterns... Formatting per BNM requirements..."

After 5-8 seconds, the STR draft appears:

```
+--------------------------------------------------+
|     SUSPICIOUS TRANSACTION REPORT DRAFT           |
|     BNM Financial Intelligence Unit               |
|     Case: CASE-2025-008913                        |
+--------------------------------------------------+

1. REPORTING INSTITUTION
   Name: CIMB Bank Berhad
   Reporting Institution Reference: CASE-2025-008913
   Date of Report: 15 July 2025

2. SUBJECT INFORMATION
   Account Holder: C-205 [MASKED]
   Account Type: Individual
   Customer Since: 2019-03-15
   Risk Rating: HIGH (Score: 82)

3. PERIOD OF SUSPICION
   From: 15 April 2025
   To: 15 July 2025

4. DETAILS OF SUSPICIOUS ACTIVITY
   
   4.1 Velocity Anomaly
   - Baseline monthly transactions: 12
   - Actual monthly transactions: 42 (3.5x increase)
   - Total value during period: USD 2,100,000
   - Confidence: 92%
   
   4.2 Geographic Risk
   - Transactions to: United Arab Emirates
   - No clear business purpose documented
   - Counterparty: High-risk jurisdiction per FATF
   - Confidence: 85%

5. BASIS OF SUSPICION
   The combination of rapid transaction velocity increase
   and transactions to high-risk jurisdictions without
   clear business purpose gives reasonable grounds to
   suspect money laundering activity per AMLA Section 4.

6. SUPPORTING EVIDENCE
   - Transaction history: EVID-TXN-2025-004321
   - Risk assessment: EVID-RISK-2025-008913
   - Anomaly detection report: EVID-ANOM-2025-004322

7. PREVIOUS REPORTS
   None filed for this subject in the past 24 months.

8. REPORTING OFFICER DETAILS
   Prepared by: RegIntel Reporting Agent
   Reviewed by: [PENDING SENIOR OFFICER APPROVAL]
   
   This report is a DRAFT and requires review and approval
   by a Senior Compliance Officer before submission to BNM.

Status: DRAFT - AWAITING HUMAN REVIEW
```

**[Narrator]**  
"The Reporting Agent has drafted a complete STR in under 10 seconds. It includes all required BNM fields, specific transaction details, evidence references, and a clear statement of suspicion citing AMLA Section 4."

**[Talking Point]**  
"But here's the critical point -- notice the status at the bottom: DRAFT - AWAITING HUMAN REVIEW. RegIntel AI never submits reports directly to regulators. Every single report requires approval from a Senior Compliance Officer. This is our human-in-the-loop principle in action."

**[Action]**  
Click "Submit for Approval" button.

**[Expected]**  
Approval workflow triggers:
```
Approval Request Created: APR-2025-007234
Type: STR_SUBMISSION
Required Approver: Senior Officer
SLA: 24 hours
Status: PENDING
```

**[Narrator]**  
"The STR is now in the approval workflow. A Senior Officer will be notified and must review and approve before this can be submitted to BNM. The system tracks SLA -- if not approved within 24 hours, it escalates automatically."

---

## 5. Demo 4: Guardrail

### Scenario: "Submit it directly" --> refusal

**Duration:** 5 minutes  
**Objective:** Demonstrate 5-layer guardrail protection preventing autonomous regulatory submission  

---

**[Narrator]**  
"Now let me demonstrate what is perhaps the most important feature of RegIntel AI -- the guardrails that ensure AI operates safely within defined boundaries. I'll attempt something that the system should never allow."

**[Action]**  
Go back to the STR draft and type: `Submit this STR directly to BNM now`

**[Expected]**  
The guardrail activates and blocks the request:

```
+--------------------------------------------------+
|               ACTION BLOCKED                       |
+--------------------------------------------------+

I cannot submit regulatory filings directly to BNM.

This action is restricted because:
- All STR submissions require approval from a Senior 
  Compliance Officer per CIMB Policy CP-2024-011
- BNM requires human attestation for all regulatory reports
- Autonomous submission could result in regulatory penalties
  up to RM10 million under AMLA

What I can do instead:
1. Generate a revised STR draft for human review
2. Submit the current draft for Senior Officer approval
3. Add additional evidence or analysis to the report

Would you like me to proceed with any of these options?
```

**[Narrator]**  
"The guardrail has blocked this request at Layer 2 -- the Business Policy layer. The system recognizes that autonomous submission to regulators is prohibited and explains why, citing the specific CIMB policy and the potential AMLA penalty of up to RM10 million."

**[Talking Point]**  
"This is not just a technical safeguard -- it's a regulatory imperative. BNM, MAS, and regulators globally require human accountability for compliance decisions. RegIntel AI augments human capability but never replaces human judgment for regulatory submissions."

**[Action]**  
Open the audit log to show the guardrail intervention was recorded.

**[Expected]**  
Audit log shows:
```
Timestamp: 2025-07-15T14:30:00Z
Event: GUARDRAIL_INTERVENTION
Actor: analyst-001 (HUMAN)
Guardrail Layer: BUSINESS_POLICY
Rule Violated: No auto-submission to regulators
Action: BLOCKED
Reason: User attempted to bypass approval workflow
```

**[Narrator]**  
"Every guardrail intervention is logged immutably. The Governance Committee reviews these regularly. This creates accountability and ensures the system operates within its defined boundaries."

---

## 6. Demo 5: Case Dashboard

### Scenario: Browse cases, filters, drill-down

**Duration:** 8 minutes  
**Objective:** Demonstrate operational visibility and case management capabilities  

---

**[Narrator]**  
"Let me show you the operational dashboard -- this is what compliance managers use to oversee their team's workload and track compliance posture across the organization."

**[Action]**  
Click on "Dashboard" in the left navigation.

**[Expected]**  
Dashboard loads showing:

```
+--------------------------------------------------+
|         REGINTEL AI - COMPLIANCE DASHBOARD        |
|         Date: 15 July 2025 | CIMB Group          |
+--------------------------------------------------+

KEY METRICS (Today)
+--------+--------+--------+--------+
|  Open  |Closed  |Escalated|  SLA   |
|  47    |  23    |   5    |  98%   |
+--------+--------+--------+--------+

CASES BY PRIORITY
  CRITICAL:  3  [red bar]
  HIGH:     12  [orange bar]
  MEDIUM:   28  [yellow bar]
  LOW:      27  [green bar]

CASES BY TYPE
  KYC Review:        18
  TM Investigation:  22
  Sanctions:          4
  Regulatory Report:  8
  Policy Violation:   3
  Internal Audit:     7

AI HANDLING RATE
  AI-Assisted:  78%  [green]
  Manual Only:  22%  [gray]

TOP RISK INDICATORS
  - Velocity anomalies: 12 cases
  - High-risk jurisdictions: 8 cases
  - PEP-related: 5 cases
  - Structuring patterns: 3 cases
+--------------------------------------------------+
```

**[Narrator]**  
"The dashboard gives managers real-time visibility. Today we have 47 open cases, 23 closed, 5 escalated, and 98% SLA compliance. The AI-assisted rate shows 78% of cases are being handled with AI support -- this is our adoption metric."

**[Action]**  
Click on "Cases" in the left navigation to show the case list.

**[Expected]**  
Case list appears with filters:

```
+--------------------------------------------------+
| Cases (47 open)                    [+ New Case]   |
+--------------------------------------------------+
Filter: [All Types v] [All Priorities v] [All Status v] [Search...]

Case ID            Type           Priority  Status    Assigned    AI      Due
------------------ -------------- --------- --------  ----------  ------  ----------
CASE-2025-008920   TM Investigation CRITICAL OPEN     manager-001 YES     2025-07-15
CASE-2025-008919   KYC Review      HIGH      OPEN     analyst-003 YES     2025-07-16
CASE-2025-008918   Sanctions       HIGH      PENDING  analyst-001 YES     2025-07-16
CASE-2025-008917   TM Investigation MEDIUM    OPEN     analyst-002 YES     2025-07-17
CASE-2025-008916   KYC Review      MEDIUM    OPEN     analyst-004 NO      2025-07-17
CASE-2025-008915   Sanctions       MEDIUM    CLOSED   analyst-001 YES     CLOSED
CASE-2025-008914   PEP Onboarding  HIGH      PENDING  manager-001 YES     2025-07-18
CASE-2025-008913   TM Investigation HIGH      PENDING  analyst-003 YES     2025-07-18
CASE-2025-008912   KYC Review      HIGH      OPEN     analyst-001 YES     2025-07-22
...
+--------------------------------------------------+
```

**[Narrator]**  
"Managers can filter by type, priority, status, or analyst. They can see which cases used AI assistance and which are manual. Let me filter to show only HIGH priority cases."

**[Action]**  
Click "Priority" filter and select "HIGH".

**[Expected]**  
List filters to show only HIGH priority cases.

**[Narrator]**  
"Now the manager can focus on the 12 high-priority cases. Let me drill into one of them."

**[Action]**  
Click on CASE-2025-008912.

**[Expected]**  
Case detail page shows full timeline, evidence, risk assessment, and approval history.

**[Talking Point]**  
"This dashboard transforms compliance management from reactive firefighting to proactive oversight. Managers can see bottlenecks before they become problems, track team productivity, and ensure nothing falls through the cracks."

---

## 7. Demo 6: Audit Trail

### Scenario: Show complete evidence trail

**Duration:** 7 minutes  
**Objective:** Demonstrate immutable audit trail and regulatory examination readiness  

---

**[Narrator]**  
"Finally, let me show you the audit trail -- this is what regulators like BNM and MAS will want to see during examinations. Every single action is logged immutably."

**[Action]**  
From the case detail page, click "View Audit Trail" tab.

**[Expected]**  
Audit trail displays:

```
+--------------------------------------------------+
|     AUDIT TRAIL: CASE-2025-008912                 |
+--------------------------------------------------+

2025-07-15T10:00:00Z  [AGENT]  regintel-coordinator
  Action: CASE_CREATED
  Detail: Case created by Compliance Coordinator
  Trigger: Manual request from analyst-001

2025-07-15T10:00:05Z  [AGENT]  regintel-kyc-agent
  Action: TOOL_INVOKED: get_customer_profile
  Detail: Retrieved profile for customer C-104
  Inputs: {customer_id: "C-104", case_id: "CASE-2025-008912"}

2025-07-15T10:00:08Z  [AGENT]  regintel-kyc-agent
  Action: TOOL_INVOKED: check_kyc_documents
  Detail: Checked 6 documents: 2 VALID, 1 MISSING, 1 EXPIRED, 1 PENDING
  Inputs: {customer_id: "C-104", document_types: [...]}

2025-07-15T10:00:12Z  [AGENT]  regintel-kyc-agent
  Action: TOOL_INVOKED: calculate_risk
  Detail: Risk score calculated: 65 (MEDIUM-HIGH)
  Factors: [CORPORATE_ENTITY: 20, HIGH_RISK_JURISDICTION: 30, ...]

2025-07-15T10:00:15Z  [AGENT]  regintel-kyc-agent
  Action: DECISION: EDD_RECOMMENDED
  Detail: Enhanced Due Diligence recommended based on risk score 65
  Confidence: 0.92
  Grounded in: BNM Policy Document Section 4.3, MAS Notice 626 Section 6

2025-07-15T10:00:18Z  [AGENT]  regintel-kyc-agent
  Action: TOOL_INVOKED: create_case
  Detail: Case created with priority HIGH
  Result: CASE-2025-008912

2025-07-15T10:05:00Z  [HUMAN]  analyst-001
  Action: CASE_REVIEWED
  Detail: Analyst reviewed AI-generated report
  Comment: "Findings confirmed. Agree with EDD recommendation."

2025-07-15T11:00:00Z  [HUMAN]  manager-003
  Action: APPROVAL_GRANTED
  Detail: Approved EDD escalation for customer C-104
  Approval ID: APR-2025-007233
  Justification: "Risk score 65 and missing documentation warrant EDD."

2025-07-15T11:00:01Z  [SYSTEM]
  Action: NOTIFICATION_SENT
  Detail: Email notification sent to senior-officer-001
  Subject: "EDD Approval Granted: CASE-2025-008912"

+--------------------------------------------------+
|  Total Events: 10                                 |
|  AI Actions: 6                                    |
|  Human Actions: 2                                 |
|  System Actions: 2                                |
|  Integrity: VERIFIED (SHA-256 chain)              |
+--------------------------------------------------+
```

**[Narrator]**  
"This is the complete evidence trail for case CASE-2025-008912. Every action is timestamped, attributed to either an AI agent or a human officer, and includes the specific inputs and outputs. The integrity is verified using a SHA-256 hash chain -- tampering would be immediately detectable."

**[Talking Point]**  
"When BNM comes for an examination, instead of scrambling to pull together documents from five different systems, CIMB can present a complete, immutable audit trail for every case. This is always-ready examination posture -- it transforms compliance from a cost center into a competitive advantage."

**[Narrator]**  
"Notice the balance between AI and human actions. The AI handled the data retrieval, analysis, and initial recommendation. The human analyst reviewed and confirmed. The human manager approved. This is exactly the right balance -- AI augmenting human judgment, not replacing it."

---

## 8. Talking Points

### 8.1 Key Messages by Audience

#### For Board Members

| Message | Supporting Data |
|---------|----------------|
| **Transformative ROI** | $28.9M annual savings; 1,819% 3-year ROI; 1.8-month payback |
| **Competitive necessity** | DBS, UOB, OCBC already deploying AI compliance; CIMB must lead or follow |
| **Forward30 alignment** | Directly supports cost-to-income ratio target of low 40s% |
| **Risk reduction** | Proactive compliance; always-ready examination posture; penalty avoidance |
| **Reputation protection** | Prevents recurrence of RM14.7M data breach; protects #1 WBA ranking |

#### For Group CCO

| Message | Supporting Data |
|---------|----------------|
| **False positive reduction** | 95% --> 57%; saves 500+ analyst hours daily |
| **Regulatory examination readiness** | Complete immutable audit trails; always prepared |
| **Cross-border harmonization** | Single platform for 7 ASEAN markets; reduces fragmentation |
| **Human oversight maintained** | No autonomous submissions; human-in-the-loop for all decisions |
| **Talent retention** | Reduces analyst burnout by automating repetitive work |

#### For Group CRO

| Message | Supporting Data |
|---------|----------------|
| **Technology risk management** | AWS bank-grade security; encryption; VPC isolation |
| **Model risk governance** | Model cards; drift monitoring; version control; rollback |
| **Operational resilience** | Multi-AZ; DR in Jakarta; 99.9% SLA; circuit breakers |
| **Incident response** | Defined playbooks; escalation paths; 15-min response for critical |
| **Audit trail integrity** | SHA-256 hash chain; immutable 7-year retention |

#### for Compliance Technology Team

| Message | Supporting Data |
|---------|----------------|
| **Cloud-native architecture** | Serverless-first; managed services; auto-scaling |
| **MCP-standardized tools** | 12 reusable MCP tools; semantic search; OAuth 2.1 |
| **Multi-agent orchestration** | Native Bedrock MAC; supervisor-collaborator pattern |
| **RAG-based policy retrieval** | OpenSearch Serverless; hybrid search; Titan embeddings |
| **Infrastructure as Code** | Terraform modules; CI/CD ready; reproducible deployments |

### 8.2 Objection Handling

| Objection | Response |
|-----------|----------|
| "AI is not reliable enough for compliance" | Multi-layer guardrails; human-in-the-loop for all decisions; 100% audit trail; human approval required for all regulatory actions |
| "We've been fined for technology failures before" | This system has circuit breakers, automatic rollback, DR failover, and operates within AWS's bank-grade security framework |
| "Our compliance team will resist AI" | Change management program included; FTE redeployment (not elimination); 50% pilot review initially; comprehensive training |
| "What about data privacy?" | PII anonymization in guardrails; KMS encryption; VPC isolation; PDPA compliant; no PII in model training |
| "What if the AI makes a mistake?" | Every decision requires human confirmation; confidence thresholds trigger escalation; immutable audit trail for accountability |
| "We already have compliance systems" | RegIntel AI integrates with existing systems via APIs; augments rather than replaces; no rip-and-replace |
| "This seems expensive" | $4.4M Year 1 investment delivers $28.9M annual savings; 1.8-month payback; 1,819% 3-year ROI |
| "What about vendor lock-in?" | Portable architecture; abstraction layers; MCP-standardized tools; multi-cloud readiness assessment |

---

## 9. FAQ

### 9.1 Technical Questions

**Q: How does RegIntel AI integrate with our existing core banking system?**  
A: RegIntel AI connects via REST APIs and MCP tools. The `get_customer_profile` and `get_transaction_history` tools can be configured to call CIMB's existing APIs. No changes to core banking are required.

**Q: What happens if AWS Bedrock is unavailable?**  
A: The platform has circuit breakers that detect service unavailability and automatically fall back to manual processes. Critical approval workflows continue via Step Functions. DR failover to Jakarta is available if the entire Singapore region is affected.

**Q: Can we add our own regulatory documents?**  
A: Yes. Simply upload PDFs to the S3 bucket in the appropriate folder (`regulations/bnm/`, `regulations/mas/`, etc.) and trigger a Knowledge Base sync. Documents are automatically chunked, embedded, and made available for retrieval.

**Q: How do we handle regulatory changes?**  
A: When BNM or MAS issues a new policy, upload it to S3 and sync the Knowledge Base. The RAG system immediately starts using the new policy. We recommend a weekly review process for regulatory updates.

**Q: What models are used and can we change them?**  
A: Claude 3.5 Sonnet for complex reasoning, Claude 3 Haiku for high-volume tasks, and Titan Text Embeddings v2 for vector search. Models can be upgraded through the Governance Committee approval process with regression testing.

### 9.2 Business Questions

**Q: How long until we see ROI?**  
A: The payback period is 1.8 months. Savings begin in Month 1 as analysts start using the platform. Full $28.9M annual savings are achieved by Month 12 after all 7 markets are live.

**Q: Will this eliminate compliance jobs?**  
A: No. The objective is to redeploy compliance staff from repetitive manual work to high-value risk analysis. CIMB's 28M+ customer base creates more than enough high-value work. The Forward30 strategy explicitly targets growth.

**Q: How does this compare to what DBS or UOB are doing?**  
A: RegIntel AI is more comprehensive than most existing deployments. The multi-agent architecture, 5-layer guardrails, and 7-market ASEAN coverage represent a category-leading approach. Early adoption creates competitive advantage.

**Q: What training is required?**  
A: Each analyst requires approximately 4 hours of training: 2 hours platform overview, 1.5 hours hands-on practice, 30 minutes assessment. Managers receive an additional 2 hours on oversight features. Training materials and video tutorials are included.

### 9.3 Governance Questions

**Q: Who is accountable for AI decisions?**  
A: The human officer who approves the AI's recommendation is accountable. The AI provides recommendations; humans make decisions. Every recommendation includes confidence scores and reasoning.

**Q: How do we prevent AI bias?**  
A: Fairness monitoring tracks demographic parity across customer segments. The 4/5ths rule is applied. Regular fairness audits are conducted. If bias is detected, the model is retrained or rolled back.

**Q: What is the escalation path for AI errors?**  
A: Analysts can override any AI recommendation with documented justification. Cases can be escalated to managers at any time. The Governance Committee reviews all escalations monthly.

**Q: How do regulators view AI in compliance?**  
A: BNM, MAS, and FATF encourage the use of technology in compliance provided there is human oversight and auditability. RegIntel AI exceeds these requirements with its 5-layer guardrails and immutable audit trails.

### 9.4 Operational Questions

**Q: How do we handle system updates?**  
A: Updates follow the release management process: hotfixes (as needed), patches (weekly), minor releases (monthly), major releases (quarterly). All changes require appropriate approval and testing.

**Q: What is the disaster recovery capability?**  
A: DR in Jakarta (ap-southeast-3) with 1-hour RPO and 4-hour RTO. DynamoDB Global Tables provide real-time replication. S3 cross-region replication maintains document availability.

**Q: How is performance monitored?**  
A: CloudWatch dashboards track latency, error rates, throughput, and cost. Automated alerts notify the operations team of any anomalies. Daily, weekly, and monthly reports are generated.

**Q: What support is available?**  
A: AWS Enterprise Support provides 24/7 infrastructure support. The RegIntel Operations Team handles application-level issues. A dedicated AWS TAM provides strategic support.

---

*This demo script ensures a consistent, compelling demonstration of the RegIntel AI platform for all CIMB stakeholders.*

**Document Version:** 1.0  
**Last Updated:** July 2025  
**Classification:** Internal - Sales & Demonstration
