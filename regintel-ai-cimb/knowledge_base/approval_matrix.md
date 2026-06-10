# Approval Authority Matrix

## CIMB Bank Berhad | RegIntel AI Platform — Compliance Knowledge Base

**Document Reference:** CIMB-APP-MAT-006  
**Version:** 4.1  
**Effective Date:** 1 January 2025  
**Next Review Date:** 31 December 2025  
**Approved By:** Board Risk Committee  
**Issuing Authority:** Group Compliance & Anti-Financial Crime Division  

---

## 1. PURPOSE AND SCOPE

### 1.1 Purpose

This Approval Authority Matrix establishes the hierarchical approval framework for all compliance-related decisions at CIMB Bank Berhad ("the Bank"). It defines the levels of approval authority required for different case types, risk scores, and transaction values, ensuring that compliance decisions are made at the appropriate level of seniority and expertise, in accordance with regulatory requirements and the Bank's risk appetite.

### 1.2 Scope

This Matrix applies to:

(a) All compliance cases processed through the RegIntel AI platform;
(b) All customer onboarding, periodic review, and remediation decisions;
(c) All suspicious transaction investigation outcomes;
(d) All Enhanced Due Diligence approvals;
(e) All regulatory reporting submissions;
(f) All compliance policy exceptions and waivers;
(g) All business line and geographic expansion proposals from a compliance perspective;
(h) All new product and service launches from an AML/CFT perspective.

### 1.3 Regulatory Basis

| Reference | Relevant Provisions |
|-----------|---------------------|
| **AMLA 2001** | Section 16 — Responsibilities of reporting institutions; MLRO appointment and functions |
| **BNM/RH/STD 028-9** | AML/CFT Policy Document Paragraphs 17–24 — Governance and oversight; Paragraphs 53–68 — EDD approval requirements |
| **BNM/RH/STD 028-11** | PEP Guidance Note — Senior management approval for PEP relationships |
| **FATF Recommendation 18** | Internal controls and foreign branches and subsidiaries |
| **FSA 2013** | Section 57 — Fit and proper requirements; governance standards |

---

## 2. APPROVAL ROLES AND RESPONSIBILITIES

### 2.1 Role Definitions

| Role | Level | Responsibilities | Designation Requirements |
|------|-------|------------------|-------------------------|
| **Compliance Analyst (CA)** | Level 1 | Alert triage; initial investigation; evidence collection; case preparation; recommendation drafting | Minimum 1 year compliance experience; completed AML certification (ICA/ACAMS or equivalent); annual proficiency assessment |
| **Senior Compliance Analyst (SCA)** | Level 2 | Complex alert investigation; QA review of Level 1 work; mentoring of junior analysts | Minimum 3 years compliance experience; advanced AML certification; demonstrated competency in investigation techniques |
| **Compliance Officer (CO)** | Level 3 | Case approval for medium-risk cases; EDD QA review; policy interpretation; training delivery | Minimum 5 years compliance/audit/legal experience; professional qualification (law, accounting, or compliance); BNM notification where applicable |
| **Senior Compliance Officer (SCO)** | Level 4 | Approval for high-risk cases; STR determination; complex EDD approvals; regulatory correspondence; stakeholder management | Minimum 8 years relevant experience; senior professional qualification; recognised industry standing |
| **Money Laundering Reporting Officer (MLRO)** | Level 5 | Final approval for all high-risk and PEP cases; STR authorisation; regulatory examination coordination; policy approval; Board reporting | Minimum 10 years relevant experience; appointment approved by Board; direct reporting line to CRO; independence from business lines |
| **Deputy MLRO (DMLRO)** | Level 5 (Acting) | Acts with full MLRO authority when MLRO is unavailable; designated by Board resolution | Same qualifications as MLRO; designated in writing by MLRO with Board notification |
| **Chief Risk Officer (CRO)** | Level 6 | Approval for matters with significant risk or reputational impact; escalation from MLRO; strategic compliance decisions | C-suite executive; Board appointment; ultimate responsibility for risk management framework |
| **Board Risk Committee (BRC)** | Level 7 | Approval for highest-risk decisions; policy approval; oversight of MLRO function; regulatory examination governance | Minimum 3 independent non-executive directors; chaired by independent director |

### 2.2 Delegation of Authority

(a) Authority may only be delegated to a role at the same or higher level as specified in this Matrix;
(b) All delegations must be documented in writing and approved by the MLRO;
(c) Delegation does not absolve the original authority holder of accountability;
(d) Emergency delegations are permitted but must be confirmed in writing within 24 hours;
(e) Delegation records are maintained in the RegIntel AI Authority Register.

---

## 3. APPROVAL LEVELS BY RISK SCORE AND CASE TYPE

### 3.1 AML_Alert Cases

AML_Alert cases are classified by priority level (P1–P4) as defined in the STR SOP. The approval requirements are as follows:

| Priority | Case Outcome | Recommended Action | Investigation By | First Review | Final Approval |
|----------|-------------|--------------------|-----------------|-------------|----------------|
| **P1 — Critical** | Substantiated suspicion | File STR | SCA | SCO | MLRO |
| **P1 — Critical** | Unsubstantiated | Close with rationale | SCA | SCO | SCO |
| **P2 — High** | Substantiated suspicion | File STR | SCA | SCO | MLRO |
| **P2 — High** | Unsubstantiated | Close with rationale | CA | SCA | CO |
| **P3 — Medium** | Substantiated suspicion | File STR | CA | CO | MLRO |
| **P3 — Medium** | Unsubstantiated | Close with rationale | CA | CO | CO |
| **P4 — Low** | Substantiated suspicion | File STR | CA | CO | MLRO |
| **P4 — Low** | Unsubstantiated | Close with rationale | CA | CO | CA (with CO spot-check 20%) |

**Escalation Triggers for AML_Alert Cases:**

- Any case involving a PEP must be escalated to MLRO regardless of priority;
- Any case involving a sanctioned entity must be escalated to MLRO immediately;
- Any case where the investigator disagrees with the approver's decision must be escalated one level;
- Any case with potential reputational impact must be escalated to SCO minimum.

### 3.2 KYC_Deficiency Cases

KYC_Deficiency cases are classified by severity (Critical, High, Medium, Low). The approval requirements are:

| Severity | Recommended Action | Remediation By | QA Review | Final Approval |
|----------|--------------------|---------------|-----------|----------------|
| **Critical** | Immediate remediation + account restrictions | RM + CO oversight | CO | MLRO |
| **High** | Remediation within 14 days | RM | CO | CO |
| **Medium** | Remediation within 30 days | RM | SCA (spot-check 30%) | CA (with SCA spot-check) |
| **Low** | Remediation within 60 days | RM | SCA (spot-check 10%) | CA |

**Escalation Triggers for KYC_Deficiency Cases:**

- Customer refuses to provide required documentation: escalate to CO immediately;
- Deficiency reveals potential identity fraud: escalate to MLRO;
- Deficiency is systemic across a customer segment: escalate to SCO for bulk remediation planning;
- Remediation overdue by more than 30 days: escalate to MLRO for exit decision;
- Critical deficiency not resolved within 5 business days: escalate to MLRO.

### 3.3 EDD_Required Cases

EDD_Required cases are classified by trigger type and customer risk profile:

| EDD Category | Risk Score | Investigation By | QA Review | Approval | Final Sign-Off |
|-------------|------------|-----------------|-----------|----------|----------------|
| **Foreign PEP** | Any | RM + SCA | SCO | MLRO | MLRO (BRC notification) |
| **Domestic PEP** | 70–100 | RM + SCA | CO | MLRO | MLRO |
| **Domestic PEP** | 40–69 | RM + CA | CO | CO | MLRO (notification) |
| **International Org PEP** | Any | RM + SCA | SCO | MLRO | BRC |
| **High-Risk Jurisdiction (Black List)** | Any | SCO | SCO | MLRO | BRC |
| **High-Risk Jurisdiction (Grey List)** | 70–100 | RM + SCA | SCO | MLRO | MLRO |
| **High-Risk Jurisdiction (Grey List)** | 40–69 | RM + CA | CO | CO | MLRO (notification) |
| **Complex Ownership** | 70–100 | RM + SCA | CO | MLRO | MLRO |
| **Complex Ownership** | 40–69 | RM + CA | CO | CO | CO |
| **Unusual Activity (High Value >RM 1M)** | 70–100 | SCA | SCO | MLRO | MLRO |
| **Unusual Activity (Medium Value RM 100K–1M)** | 40–69 | CA | CO | CO | MLRO (notification) |
| **Unusual Activity (Lower Value <RM 100K)** | 40–69 | CA | CO | CO | CO |
| **Correspondent Banking** | Any | RM + SCO | SCO | MLRO | BRC |

**Escalation Triggers for EDD_Required Cases:**

- Customer refuses to cooperate with EDD: escalate to MLRO for exit decision;
- Document fraud identified during EDD: escalate to MLRO immediately; STR may be required;
- Confirmed sanctions match during EDD: freeze and escalate to MLRO immediately;
- SoF/SoW cannot be verified to satisfaction: escalate to SCO for decision on conditional acceptance or decline;
- EDD case exceeds 30-day standard timeline: escalate to SCO for extension approval or exit decision.

### 3.4 STR_Review Cases

STR_Review cases have uniform approval requirements given their regulatory significance:

| Case Stage | Responsible | Approval |
|-----------|-------------|----------|
| **Initial Detection / Alert Triage** | CA / SCA | CA (P3/P4) / SCA (P1/P2) |
| **Full Investigation** | CA / SCA | SCO review before MLRO submission |
| **Investigation Report Approval** | SCO | SCO sign-off before MLRO review |
| **STR Filing Decision** | MLRO | MLRO only — no delegation permitted |
| **STR Submission to NAFCC** | MLRO | MLRO electronic authorisation in goAML |
| **Post-STR Monitoring Setup** | SCO | MLRO approval for monitoring parameters |
| **STR Closure** | SCO | MLRO |

**Special STR Approval Rules:**

(a) The MLRO may not delegate the STR filing decision under any circumstances;
(b) If the MLRO is unavailable, the Deputy MLRO may make the decision with subsequent confirmation;
(c) If both MLRO and DMLRO are unavailable, the STR must be filed within the statutory 15-day deadline by the most senior Compliance Officer available, with retrospective MLRO review and documentation;
(d) All STR decisions must be documented in the STR Decision Register with full rationale;
(e) Any decision NOT to file an STR where the statutory threshold may be met requires MLRO sign-off and BRC notification.

### 3.5 Regulatory_Report Cases

Regulatory_Report cases are classified by report type and regulatory significance:

| Report Type | Preparation By | Review By | Approval | Final Sign-Off |
|-------------|---------------|-----------|----------|----------------|
| **Cash Transaction Report (CTR)** | Automated system + CA verification | CO | CO | CO |
| **STR Statistics Report (Monthly)** | SCA | SCO | MLRO | MLRO |
| **AML/CFT Risk Assessment (Annual)** | SCO | MLRO | CRO | BRC |
| **BNM AML/CFT Returns (Periodic)** | CA / SCA | CO / SCO | MLRO | MLRO |
| **Ad-hoc BNM Request** | SCA | SCO | MLRO | MLRO |
| **Targeted Financial Sanctions Report** | SCA | SCO | MLRO | CRO |
| **Correspondent Banking Return** | RM + SCA | SCO | MLRO | MLRO |
| **New Product Risk Assessment** | SCO + Business Unit | MLRO | CRO | BRC (if high risk) |
| **Policy Exception Request** | CO | SCO | MLRO | CRO / BRC (depending on materiality) |
| **Bulk Remediation Plan** | SCO | MLRO | CRO | BRC |

---

## 4. AUTO-APPROVAL THRESHOLDS

### 4.1 Auto-Approval Criteria

Certain low-risk compliance activities may be auto-approved by the RegIntel AI system without human intervention, subject to the following strict criteria:

| Case Type | Auto-Approval Criteria | System Validation | Post-Approval Review |
|-----------|----------------------|-------------------|---------------------|
| **KYC Deficiency — Low** | Customer provides updated document that exactly matches existing KYC record (e.g., renewed MyKad with same details) | Automated document OCR match; automated date validity check; no risk tier change | Random spot-check 5% by CA monthly |
| **Periodic Review — Low Risk** | No changes to customer information; no screening alerts; no unusual transactions; risk score unchanged | Automated data comparison; automated screening check; automated transaction analysis | Random spot-check 10% by CA quarterly |
| **AML Alert — False Positive** | Alert triggered by known and documented legitimate pattern (e.g., salary credit on fixed date); pattern matches pre-approved whitelist | Automated whitelist matching; pattern recognition validation | Spot-check 15% by SCA monthly |
| **Screening Alert — False Positive** | Name match resolved as false positive using automated matching rules (different date of birth, different nationality, different address) | Automated false positive resolution with >95% confidence score | Spot-check 20% by CO monthly |

### 4.2 Auto-Approval Exclusions

Auto-approval is **never** permitted for:

(a) Any case involving a PEP;
(b) Any case involving a sanctioned entity;
(c) Any case where the customer risk tier is High (Tier 1);
(d) Any case involving a FATF Black List or Grey List jurisdiction;
(e) Any case with transaction value exceeding RM 500,000;
(f) Any case involving correspondent banking;
(g) Any STR filing decision;
(h) Any case where a previous iSAR has been filed on the same customer within 12 months;
(i) Any case flagged for manual review by the system.

### 4.3 Auto-Approval Audit Trail

All auto-approved cases must maintain:

(a) Complete system log of the automated decision rationale;
(b) Record of the validation checks that were passed;
(c) Timestamp of the auto-approval;
(d) Unique reference number for audit trail;
(e) Flag for inclusion in post-approval spot-check samples.

---

## 5. ESCALATION TRIGGERS

### 5.1 Standard Escalation Triggers

The following events require escalation to the next higher authority level:

| Trigger | From | To | Timeline |
|---------|------|-----|----------|
| Investigator disagrees with approver's decision | CA/SCA | Next level up | Immediate |
| Case exceeds maximum investigation timeline | Investigator | SCO | Day before deadline |
| Customer is uncooperative or hostile | RM | CO | Within 24 hours |
| Document fraud or identity theft suspected | CA/SCA | MLRO | Immediate (within 2 hours) |
| Confirmed sanctions match | CA/SCA | MLRO | Immediate (within 2 hours) |
| Potential TF/PF indicators identified | CA/SCA | MLRO | Immediate (within 2 hours) |
| Regulatory or law enforcement inquiry received | Any staff | MLRO | Immediate (within 2 hours) |
| Significant adverse media (national coverage) | CA/SCA | MLRO | Within 4 hours |
| Case involves another financial institution's employee/director | CA/SCA | MLRO | Within 24 hours |
| Customer threatens legal action | Any staff | SCO / MLRO | Within 24 hours |

### 5.2 Emergency Escalation Protocol

For situations requiring immediate escalation outside normal reporting lines:

**Tier 1 — Immediate (Within 2 Hours):**
- Confirmed sanctions match
- Terrorism financing suspicion
- Proliferation financing suspicion
- Document fraud / identity theft
- Regulatory enforcement action

**Escalation Path:** CA/SCA → MLRO → CRO → CEO (if reputational crisis)

**Tier 2 — Urgent (Within 4 Hours):**
- PEP-related significant suspicion
- Large suspicious transaction (>RM 5 million)
- Adverse media with national coverage
- Law enforcement request for information

**Escalation Path:** CA/SCA → SCO → MLRO → CRO

**Tier 3 — Priority (Within 24 Hours):**
- Customer refusal to cooperate with EDD
- Complex ownership with unclear beneficial ownership
- Jurisdiction risk change (FATF list update affecting existing customers)
- Internal control failure with compliance impact

**Escalation Path:** CA/SCA → CO → SCO → MLRO

### 5.3 Escalation Documentation

All escalations must be documented with:

(a) Date and time of escalation;
(b) Name and role of the person escalating;
(c) Name and role of the recipient;
(d) Detailed description of the trigger and circumstances;
(e) Any immediate actions taken;
(f) Response from the recipient;
(g) Resolution and outcome.

---

## 6. DUAL APPROVAL REQUIREMENTS

### 6.1 Mandatory Dual Approval Scenarios

The following decisions require approval by two independent authorities:

| Scenario | Primary Approver | Second Approver | Both Must Approve |
|----------|-----------------|-----------------|-------------------|
| **Foreign PEP onboarding** | MLRO | SCO (independent verification) | Yes |
| **Correspondent banking relationship** | MLRO | BRC representative | Yes |
| **FATF Black List jurisdiction** | MLRO | CRO | Yes |
| **STR filing on politically sensitive customer** | MLRO | SCO | Yes |
| **Relationship exit — high-value customer (>RM 10M)** | MLRO | CRO | Yes |
| **Policy exception/waiver** | MLRO | CRO (if material) / BRC (if significant) | Yes |
| **New high-risk product launch** | MLRO | BRC | Yes |
| **Defensive STR filing decision** | MLRO | SCO | Yes |
| **Bulk remediation plan approval** | SCO | MLRO | Yes |
| **Emergency approval outside authority** | Acting approver | MLRO (retrospective within 24 hours) | Retrospective approval required |

### 6.2 Dual Approval Process

(a) The primary approver reviews the case and documents their decision;
(b) The case is then routed to the second approver who conducts an independent review;
(c) Both approvers must approve for the decision to proceed;
(d) If either approver rejects, the case is escalated to the next higher level;
(e) Both approvals are documented in the RegIntel AI workflow with timestamps.

---

## 7. EMERGENCY APPROVAL PROCEDURES

### 7.1 Emergency Circumstances

Emergency approval procedures may be invoked when:

(a) There is an imminent risk of regulatory breach (e.g., STR filing deadline approaching);
(b) A sanctions match requires immediate action to prevent a violation;
(c) Law enforcement requires immediate cooperation;
(d) A system failure prevents normal workflow routing;
(e) A public holiday or after-hours situation requires urgent decision-making.

### 7.2 Emergency Approval Process

**Step 1 — Identification:**
The staff member identifies the emergency and documents the circumstances.

**Step 2 — Immediate Notification:**
Notify the MLRO (or DMLRO if MLRO unavailable) via phone and email.

**Step 3 — Verbal Approval:**
The MLRO/DMLRO may grant verbal approval with:
- Clear decision and conditions;
- Names of both parties;
- Date and time;
- Unique reference number.

**Step 4 — System Documentation:**
The approval is recorded in the RegIntel AI system with "Emergency Approval" flag.

**Step 5 — Written Confirmation:**
Written confirmation of the approval is provided within 24 hours.

**Step 6 — Retrospective Review:**
All emergency approvals are reviewed at the next MLRO meeting and reported to the BRC.

### 7.3 Emergency Approval Limits

| Acting Approver | Maximum Decision Value / Authority | Time Limit |
|-----------------|-----------------------------------|------------|
| **SCO** | Can approve STR filing; can approve Tier 1 case closures | Up to 48 hours pending MLRO confirmation |
| **CO** | Can approve Tier 2 case closures; can approve KYC deficiency remediation | Up to 24 hours pending SCO confirmation |
| **DMLRO** | Full MLRO authority | Full authority until MLRO returns |
| **CRO** | Full authority including policy exceptions | Full authority in MLRO absence |

---

## 8. EXCEPTION AND WAIVER PROCESS

### 8.1 Policy Exception Requests

Requests for exceptions to compliance policy requirements must follow the formal exception process:

| Exception Type | Approval Required | Documentation |
|---------------|-------------------|---------------|
| **Minor procedural deviation** | CO | Exception request form with rationale and risk assessment |
| **Material policy deviation** | MLRO | Full exception request with business case, risk assessment, mitigation measures, and time limit |
| **Significant policy deviation** | BRC | Exception request with CRO endorsement, comprehensive risk assessment, legal opinion, and sunset clause |

### 8.2 Exception Conditions

All exceptions must be:

(a) Documented in writing with full rationale;
(b) Time-limited (maximum 12 months, renewable with re-approval);
(c) Subject to enhanced monitoring;
(d) Reported to the BRC quarterly;
(e) Reviewed at each policy cycle for incorporation or termination.

### 8.3 Waiver Prohibition

The following may **never** be waived:

(a) STR filing obligations;
(b) Sanctions compliance requirements;
(c) PEP identification and screening requirements;
(d) Record keeping requirements;
(e) MLRO independence requirements;
(f) Board reporting requirements.

---

## 9. REPORTING AND GOVERNANCE

### 9.1 Approval Metrics

The following metrics are reported monthly to the MLRO and quarterly to the BRC:

| Metric | Target | Measurement |
|--------|--------|-------------|
| Cases approved within SLA | ≥ 95% | By case type and priority |
| Auto-approval accuracy (post-check) | ≥ 99% | Spot-check results |
| Escalation rate | Trend only | Percentage of cases escalated |
| Emergency approval frequency | ≤ 2 per month | Exception tracking |
| Policy exception rate | ≤ 1% of cases | Exception register |
| Dual approval compliance | 100% | Workflow tracking |

### 9.2 Authority Register

The RegIntel AI platform maintains an Authority Register containing:

(a) All appointed approvers with their authority levels;
(b) Delegation records;
(c) Training and certification status;
(d) Approval decision history;
(e) Exception and waiver records.

---

**END OF DOCUMENT**

*This document is confidential and proprietary to CIMB Bank Berhad. Unauthorized distribution, reproduction, or disclosure is strictly prohibited.*
