# Regulatory Reporting Guide

## CIMB Bank Berhad | RegIntel AI Platform — Compliance Knowledge Base

**Document Reference:** CIMB-REG-RPT-007  
**Version:** 3.2  
**Effective Date:** 1 January 2025  
**Next Review Date:** 31 December 2025  
**Approved By:** Board Risk Committee  
**Issuing Authority:** Group Compliance & Anti-Financial Crime Division  

---

## 1. PURPOSE AND SCOPE

### 1.1 Purpose

This Regulatory Reporting Guide establishes the comprehensive framework for the preparation, validation, approval, and submission of all regulatory reports required by Bank Negara Malaysia ("BNM") and other competent authorities in connection with anti-money laundering, counter-terrorism financing, and proliferation financing (AML/CFT/PF) compliance. This Guide ensures that CIMB Bank Berhad ("the Bank") meets its statutory and regulatory reporting obligations in a timely, accurate, and consistent manner.

### 1.2 Scope

This Guide applies to:

(a) All regulatory reports submitted to BNM under AML/CFT/PF requirements;
(b) All reports submitted to the National Anti-Financial Crime Centre ("NAFCC") through the goAML system;
(c) All ad-hoc regulatory submissions requested by BNM or NAFCC;
(d) All internal management information reports used to support regulatory compliance governance;
(e) All staff involved in the regulatory reporting process, including compliance, risk, operations, finance, and IT personnel.

### 1.3 Regulatory Basis

| Reference | Relevant Provisions |
|-----------|---------------------|
| **AMLA 2001** | Sections 14A, 16, 66F — Suspicious transaction reporting; record keeping; compliance programme requirements |
| **BNM/RH/STD 028-9** | AML/CFT Policy Document Paragraphs 79–95 — Reporting obligations |
| **BNM/RH/STD 028-12** | Suspicious Transaction Reporting — Guidance Note |
| **BNM/RH/STD 028-10** | Targeted Financial Sanctions — Policy Document |
| **FSA 2013** | Sections 83, 232 — Regulatory returns and reporting requirements |
| **NAFCC Act 2019** | Functions and powers of NAFCC as Malaysia's Financial Intelligence Unit |
| **FATF Recommendation 20** | Reporting of suspicious transactions |
| **FATF Recommendation 29** | Financial Intelligence Units |
| **FATF Recommendation 36** | International instruments |

---

## 2. REPORTING OBLIGATIONS TO BNM

### 2.1 Overview of Reporting Obligations

As a licensed bank under the Financial Services Act 2013, CIMB Bank Berhad has extensive reporting obligations to BNM. These obligations can be categorised as follows:

| Category | Description | Legal Basis |
|----------|-------------|-------------|
| **Suspicious Transaction Reports (STRs)** | Reports of suspicious transactions submitted to NAFCC via goAML | AMLA 2001 Section 14A |
| **Cash Transaction Reports (CTRs)** | Reports of cash transactions exceeding RM 50,000 | AMLA 2001 Section 15 |
| **Electronic Funds Transfer Reports (EFTRs)** | Reports of domestic and cross-border electronic funds transfers | AMLA 2001 Section 15A |
| **Targeted Financial Sanctions Reports** | Reports on asset freezing and sanctions compliance | BNM/RH/STD 028-10 |
| **Regulatory Returns** | Periodic statistical and information returns to BNM | FSA 2013; BNM AML/CFT Policy Document |
| **Ad-hoc Reports** | Specific information requested by BNM on an as-needed basis | FSA 2013 Section 83 |
| **Self-Assessment / Attestation** | Annual AML/CFT control self-assessment | BNM/RH/STD 028-9 |
| **Risk Assessment Reports** | Institution-wide ML/TF risk assessment | BNM/RH/STD 028-9 Paragraphs 17–24 |

### 2.2 Reporting Governance Structure

| Role | Reporting Responsibility |
|------|-------------------------|
| **Board of Directors / BRC** | Receives quarterly reporting MI; approves risk assessment |
| **MLRO** | Authorises all STR submissions; approves regulatory returns; serves as BNM liaison |
| **Senior Compliance Officer** | Manages regulatory reporting team; reviews all returns; quality assurance |
| **Compliance Officer** | Prepares and validates regulatory returns; coordinates with business units |
| **Compliance Analyst** | Data extraction; report preparation; validation testing |
| **Data Analytics Team** | Automated reporting infrastructure; data quality monitoring |
| **IT Division** | System maintenance; data feed integrity; goAML connectivity |

---

## 3. REPORT TYPES AND FREQUENCIES

### 3.1 Suspicious Transaction Reports (STRs)

**Reporting Authority:** National Anti-Financial Crime Centre (NAFCC)  
**Submission Channel:** goAML portal (https://goaml.nafcc.gov.my)  
**Frequency:** Event-driven (within 15 calendar days of detection)

**Report Content:**

| Field Category | Required Information |
|---------------|---------------------|
| **Reporting Entity** | CIMB Bank Berhad's registration number, address, MLRO contact details |
| **Subject Information** | Full name, aliases, identification numbers, dates of birth, nationalities, addresses, occupations |
| **Account Information** | All relevant account numbers, types, currencies, and dates of opening |
| **Transaction Details** | Dates, amounts, currencies, transaction types, narrative descriptions, channels, and counterparties |
| **Suspicion Grounds** | Comprehensive narrative explaining the basis for knowledge, suspicion, or reasonable grounds to suspect ML/TF/PF |
| **Report History** | Whether previous STRs have been filed on the same subject |
| **Supporting Documents** | All relevant evidence attached (transaction records, KYC files, investigation reports) |

**Quality Standards:**

(a) Narrative must be minimum 500 words and maximum 3,000 words;
(b) All transactions referenced in the narrative must be listed with exact amounts and dates;
(c) Customer identification information must match the Bank's KYC records exactly;
(d) Supporting documents must be in PDF format, individually named, and cross-referenced in the narrative;
(e) The STR must be filed in English or Malay (English preferred for cross-border cases).

### 3.2 Cash Transaction Reports (CTRs)

**Reporting Authority:** Bank Negara Malaysia  
**Submission Channel:** RENTAS Regulatory Reporting Module / Manual submission  
**Frequency:** Within 15 business days following the month of transaction  
**Threshold:** Single cash transaction exceeding RM 50,000 or equivalent in foreign currency

**Reportable Transactions:**

| Transaction Type | Threshold | Aggregation |
|-----------------|-----------|-------------|
| **Cash deposit** | RM 50,000 per transaction | Aggregate multiple deposits by the same customer on the same day across all branches |
| **Cash withdrawal** | RM 50,000 per transaction | Aggregate multiple withdrawals by the same customer on the same day across all branches |
| **Currency exchange (cash)** | RM 50,000 equivalent per transaction | Aggregate same-day transactions |
| **Purchase of monetary instruments (cash)** | RM 50,000 per transaction | Include cashier's orders, demand drafts, traveller's cheques purchased with cash |
| **Safe deposit box access (cash)** | RM 50,000 per access | Report cash placed into or removed from safe deposit box |

**Exemptions:**

(a) Transactions between financial institutions;
(b) Transactions involving the Malaysian government or BNM;
(c) Transactions conducted for AML/CFT compliance purposes (e.g., sting operations);
(d) Transactions where the customer is another reporting institution.

**Data Requirements:**

| Data Field | Format | Validation |
|-----------|--------|------------|
| Transaction date | YYYY-MM-DD | Must be within the reporting month |
| Transaction time | HH:MM:SS | 24-hour format |
| Branch code | 4-digit code | Must match registered branch code |
| Customer name | Full legal name | Must match KYC record |
| Customer ID type | MyKad/Passport/Others | Must match KYC record |
| Customer ID number | As per ID document | Must match KYC record |
| Nationality | ISO 3166-1 alpha-3 | 3-letter country code |
| Date of birth | YYYY-MM-DD | Must match KYC record |
| Occupation | BNM occupation code | Must match KYC code |
| Transaction type | Deposit/Withdrawal/Exchange/Others | From defined list |
| Currency | ISO 4217 | 3-letter currency code |
| Amount | Numeric (2 decimal places) | Positive number; must match source system |
| Purpose of transaction | Narrative (max 200 characters) | Customer-declared purpose |
| Source of funds | Narrative (max 200 characters) | Origin of cash |

### 3.3 Electronic Funds Transfer Reports (EFTRs)

**Reporting Authority:** Bank Negara Malaysia  
**Submission Channel:** RENTAS Regulatory Reporting Module  
**Frequency:** Within 15 business days following the month of transaction  
**Threshold:** All wire transfers ≥ RM 10,000 (domestic) and all cross-border wire transfers regardless of amount

**Reportable Transactions:**

| Transfer Type | Threshold | Direction |
|--------------|-----------|-----------|
| **Domestic wire transfer** | RM 10,000 or above | Outbound from CIMB |
| **Cross-border wire transfer (outbound)** | No threshold | All outbound cross-border transfers |
| **Cross-border wire transfer (inbound)** | No threshold | All inbound cross-border transfers |
| **SWIFT gpi transfers** | Per above thresholds | As per domestic/cross-border rules |
| **MEPS transfers** | RM 10,000 or above | Outbound domestic |
| **RENTAS transfers** | RM 10,000 or above | Outbound domestic |

**Data Requirements:**

| Data Field | Format | Source |
|-----------|--------|--------|
| Message type | MT103/MT202/MT199/etc. | SWIFT message |
| Reference number | Unique reference | Core banking system |
| Value date | YYYY-MM-DD | SWIFT message |
| Ordering customer name | Full name | SWIFT field 50 |
| Ordering customer account | Account number | SWIFT field 50 |
| Ordering institution | BIC or name | SWIFT field 52 |
| Beneficiary customer name | Full name | SWIFT field 59 |
| Beneficiary customer account | Account number | SWIFT field 59 |
| Beneficiary institution | BIC or name | SWIFT field 57 |
| Intermediary institution | BIC or name | SWIFT field 56 |
| Currency and amount | ISO 4217 + numeric | SWIFT field 32A |
| Purpose of payment | Narrative | SWIFT field 70 |
| Originator reference | Reference | SWIFT field 20 |

### 3.4 Targeted Financial Sanctions (TFS) Reports

**Reporting Authority:** Bank Negara Malaysia  
**Submission Channel:** BNM TFS Reporting Portal  
**Frequency:** Event-driven and periodic

**Report Types:**

| Report Type | Trigger | Timeline | Content |
|-------------|---------|----------|---------|
| **Freezing Report** | Upon freezing assets of a designated person/entity | Within 24 hours of freezing action | Details of frozen assets, values, account numbers, date of designation |
| **Monthly TFS Return** | Monthly summary of all TFS actions | By the 10th of the following month | All freezing, unfreezing, and reporting actions during the month |
| **False Positive Report** | Sanctions screening system false positive statistics | Quarterly | Number of alerts, true matches, false positives, and resolution times |
| **Delisting Report** | Upon removal of a person/entity from sanctions list | Within 24 hours of delisting | Confirmation of unfreezing actions and asset status |

### 3.5 Periodic Regulatory Returns

| Return Name | Frequency | Submission Deadline | Submitting Authority | Responsible Division |
|-------------|-----------|---------------------|---------------------|---------------------|
| **AML/CFT Statistical Return** | Monthly | 15th of following month | BNM | Group Compliance & AFC |
| **STR Statistics Summary** | Monthly | 15th of following month | NAFCC (via goAML dashboard) | Group Compliance & AFC |
| **CTR Monthly Return** | Monthly | 15th of following month | BNM | Group Compliance & AFC |
| **EFTR Monthly Return** | Monthly | 15th of following month | BNM | Group Compliance & AFC |
| **Sanctions Screening Statistics** | Quarterly | 15th of following month | BNM | Group Compliance & AFC |
| **AML/CFT Risk Assessment** | Annual | Within 3 months of financial year end | BNM | Group Compliance & AFC |
| **Compliance Officer Attestation** | Annual | With risk assessment submission | BNM | MLRO |
| **Correspondent Banking Return** | Annual | Within 3 months of calendar year end | BNM | Group Compliance & AFC |
| **New Product Risk Assessment** | As required | Before product launch | BNM | Group Compliance & AFC |
| **Internal Control Self-Assessment** | Annual | Within 3 months of financial year end | BNM | Group Compliance & AFC |

### 3.6 Annual AML/CFT Risk Assessment

The Annual AML/CFT Risk Assessment is the Bank's most comprehensive regulatory report. It must include:

| Section | Content Requirements |
|---------|---------------------|
| **Executive Summary** | Key findings, risk rating changes, and management actions |
| **Risk Assessment Methodology** | Description of the risk assessment approach, including inherent and residual risk scoring |
| **Business Unit Risk Profiles** | ML/TF risk assessments for each business unit (retail, corporate, investment banking, treasury, trade finance, digital) |
| **Geographic Risk Assessment** | Risk ratings for all jurisdictions where the Bank operates or has exposure |
| **Product/Service Risk Assessment** | Risk ratings for all products and services, including new products launched during the year |
| **Channel Risk Assessment** | Risk ratings for all distribution channels |
| **Customer Risk Distribution** | Breakdown of customers by risk tier with trend analysis |
| **Control Effectiveness Assessment** | Evaluation of the effectiveness of all AML/CFT controls using a standardised maturity model |
| **Residual Risk Assessment** | Overall residual risk after application of controls |
| **Gap Analysis and Action Plan** | Identification of control gaps and the remediation action plan with timelines |
| **Emerging Risks** | Assessment of new and emerging ML/TF threats and typologies |
| **Regulatory Compliance Status** | Summary of compliance with all BNM requirements and any regulatory findings |

---

## 4. SUBMISSION TIMELINES

### 4.1 Timeline Summary

| Report Type | Trigger | Submission Deadline | Responsible Officer | Approval Required |
|-------------|---------|---------------------|---------------------|-------------------|
| **STR** | Detection of suspicious transaction | 15 calendar days from detection | MLRO | MLRO |
| **CTR** | Cash transaction >RM 50,000 | 15 business days after month-end | Compliance Officer | Compliance Officer |
| **EFTR** | Wire transfer meeting threshold | 15 business days after month-end | Compliance Officer | Compliance Officer |
| **TFS Freezing Report** | Asset freezing action | Within 24 hours | MLRO | MLRO |
| **TFS Monthly Return** | Calendar month end | 10th of following month | Compliance Officer | Compliance Officer |
| **Monthly AML/CFT Stats** | Calendar month end | 15th of following month | Compliance Officer | Compliance Officer |
| **Quarterly Sanctions Stats** | Calendar quarter end | 15th of following month | Compliance Officer | SCO |
| **Annual Risk Assessment** | Financial year end | Within 3 months of FY end | SCO | MLRO + CRO |
| **Ad-hoc BNM Request** | BNM request | As specified in request (typically 7–14 days) | SCO | MLRO |
| **Ad-hoc NAFCC Request** | NAFCC request | As specified in request | MLRO | MLRO |
| **Compliance Officer Attestation** | Annual | With risk assessment | MLRO | MLRO |

### 4.2 Late Submission Protocol

If a submission deadline cannot be met:

(a) Identify the cause of the delay immediately;
(b) Notify the MLRO and the requesting authority (BNM/NAFCC) as soon as the risk of delay is identified;
(c) Request an extension from the authority with a justified explanation;
(d) Document the reason for the delay and the steps being taken to prevent recurrence;
(e) Escalate to the CRO and BRC if the delay exceeds 5 business days past the deadline;
(f) Include the late submission incident in the quarterly compliance reporting to the BRC.

---

## 5. REPORT QUALITY STANDARDS

### 5.1 Accuracy Standards

All regulatory reports must achieve the following accuracy standards:

| Standard | Requirement | Validation Method |
|----------|------------|-------------------|
| **Data accuracy** | 100% of data fields must be accurate when compared to source systems | Automated reconciliation + manual sample testing |
| **Calculation accuracy** | All calculated fields must be mathematically correct | Automated formula validation |
| **Customer identification accuracy** | Customer names and identification numbers must exactly match KYC records | Automated cross-reference with KYC database |
| **Transaction amount accuracy** | Transaction amounts must exactly match core banking system records | Automated reconciliation |
| **Exchange rate accuracy** | Currency conversions must use BNM's published rates for the transaction date | Automated rate validation |

### 5.2 Completeness Standards

| Standard | Requirement | Validation Method |
|----------|------------|-------------------|
| **Field completeness** | 100% of mandatory fields populated | Automated completeness check |
| **Narrative completeness** | All narratives must address the required content | Manual review checklist |
| **Supporting document completeness** | All referenced supporting documents must be attached | Document index validation |
| **Historical coverage** | Report period must be fully covered with no gaps | Automated date range validation |

### 5.3 Consistency Standards

| Standard | Requirement | Validation Method |
|----------|------------|-------------------|
| **Inter-report consistency** | Data reported across different reports for the same period must be consistent | Cross-report reconciliation |
| **Period-on-period consistency** | Significant variances (>10%) from previous periods must be explained | Variance analysis with narrative |
| **Internal-external consistency** | Reported data must be consistent with published financial statements and other external disclosures | Reconciliation with Finance records |

### 5.4 Timeliness Standards

| Standard | Requirement | Monitoring Method |
|----------|------------|-------------------|
| **On-time submission** | ≥ 98% of all regulatory reports submitted on or before the deadline | Automated deadline tracking dashboard |
| **Early completion** | Reports should be ready for approval 2 business days before the deadline | Internal SLA monitoring |
| **Contingency buffer** | Critical reports (STRs) must be ready for submission 3 days before the statutory deadline | MLRO review timeline tracking |

---

## 6. DATA REQUIREMENTS BY REPORT TYPE

### 6.1 Data Sources

| Report Type | Primary Data Source | Secondary Data Source | Data Extraction Method |
|-------------|--------------------|----------------------|----------------------|
| **STR** | RegIntel AI Case Management; Investigation report | Core Banking System (CBS); KYC Database | Manual compilation; goAML portal entry |
| **CTR** | Core Banking System — Cash Transaction Log | Branch transaction logs; ATM/CDM logs | Automated extraction; manual validation |
| **EFTR** | SWIFT Alliance; MEPS; RENTAS | Core Banking System | Automated extraction from SWIFT messages |
| **TFS Reports** | Sanctions Screening System; Account Management System | Freeze/unfreeze transaction logs | System-generated reports |
| **Monthly Stats** | RegIntel AI Analytics Dashboard; CBS | STR Register; Alert statistics | Automated dashboards; manual consolidation |
| **Annual Risk Assessment** | RegIntel AI Risk Engine; Business Unit inputs | External risk data (FATF, World Bank) | Template-based compilation |

### 6.2 Data Quality Controls

The following data quality controls are applied to all regulatory reports:

| Control | Description | Frequency | Responsible |
|---------|-------------|-----------|-------------|
| **Data reconciliation** | Reconciliation between source system totals and report totals | Every report | Compliance Analyst |
| **Exception reporting** | Identification and resolution of data exceptions (nulls, outliers, duplicates) | Every report | Compliance Analyst |
| **Reasonableness check** | Comparison of reported data against historical trends and benchmarks | Every report | Compliance Officer |
| **Sample testing** | Detailed validation of a random sample of records | Monthly returns | SCO |
| **External data validation** | Cross-reference with external data sources where applicable | Quarterly | Compliance Analyst |
| **Audit trail review** | Review of data extraction audit trails for integrity | Monthly | IT Division |

### 6.3 Data Retention

All regulatory report data, source extracts, and validation records must be retained for:

| Report Type | Retention Period | Format |
|-------------|-----------------|--------|
| **STR data** | 6 years from submission | Electronic (goAML + internal archive) |
| **CTR data** | 6 years from submission | Electronic |
| **EFTR data** | 6 years from submission | Electronic |
| **TFS reports** | 7 years from submission | Electronic |
| **Monthly/Quarterly returns** | 7 years from submission | Electronic |
| **Annual risk assessment** | Permanent (all versions) | Electronic |
| **Ad-hoc reports** | 7 years from submission | Electronic |
| **Data extracts and reconciliation** | 7 years from report date | Electronic |

---

## 7. COMMON REPORTING ERRORS AND HOW TO AVOID THEM

### 7.1 STR Reporting Errors

| Common Error | Cause | Prevention | Impact |
|-------------|-------|------------|--------|
| **Vague or generic narrative** | Template-driven writing; insufficient investigation | Mandatory narrative quality checklist; minimum word count; SCO review before MLRO | STR rejection by NAFCC; regulatory criticism |
| **Incorrect customer identification** | Data entry error; mismatch between KYC and STR | Automated KYC data pull into goAML; validation rule | Incorrect identification; investigation complications |
| **Missing transactions** | Incomplete transaction extraction; date range error | Automated transaction extraction; date range validation | Incomplete picture of suspicious activity |
| **Unsupported allegations** | Narrative makes claims not supported by evidence | Evidence index cross-reference; mandatory attachment of all referenced documents | Loss of credibility with NAFCC |
| **Late filing** | Delayed investigation; MLRO unavailability | Investigation SLA monitoring; priority-based workflow; DMLRO coverage | Regulatory penalty; potential criminal liability |
| **Tipping off in narrative** | Narrative contains information that could alert the subject | MLRO review for tipping off risk; narrative quality standards | Criminal offence under AMLA 2001 Section 14 |
| **Duplicate STR filing** | Failure to check for previous STRs on same customer | Automated previous STR check in RegIntel AI | Operational inefficiency; potential confusion at NAFCC |

### 7.2 CTR/EFTR Reporting Errors

| Common Error | Cause | Prevention | Impact |
|-------------|-------|------------|--------|
| **Aggregation errors** | Failure to aggregate same-day transactions by same customer | Automated aggregation logic in extraction system | Under-reporting; regulatory penalty |
| **Threshold calculation errors** | Currency conversion errors; incorrect threshold application | Automated threshold checking with BNM exchange rates | Incorrect reporting; false negatives |
| **Incomplete customer data** | Missing occupation code; incorrect nationality | KYC data quality programme; automated validation against KYC database | Incomplete reports; BNM rejection |
| **Duplicate reporting** | Same transaction reported twice due to system error | Deduplication logic; transaction unique identifier validation | Over-reporting; data quality issues |
| **Exemption misapplication** | Incorrectly exempting reportable transactions | Exemption whitelist validation; manual review of exemptions | Under-reporting; regulatory finding |

### 7.3 TFS Reporting Errors

| Common Error | Cause | Prevention | Impact |
|-------------|-------|------------|--------|
| **Delayed freezing report** | Delay between freezing action and report submission | Automated freezing report triggered by system action | Regulatory penalty; sanctions violation |
| **Incomplete asset listing** | Failure to identify all assets of designated person | Comprehensive asset search across all systems | Incomplete compliance with freezing obligation |
| **Incorrect asset valuation** | Outdated valuation; incorrect currency conversion | Real-time valuation; BNM rate application | Incorrect reporting; potential for incomplete freezing |

### 7.4 General Reporting Errors

| Common Error | Cause | Prevention | Impact |
|-------------|-------|------------|--------|
| **Using wrong report template** | Failure to update to latest BNM template version | Template version control; automatic update notification | Report rejection; resubmission required |
| **Incorrect reporting period** | Date range errors; period cut-off errors | Automated period selection; date range validation | Incorrect data reported |
| **Missing approver sign-off** | Workflow failure; approver unavailability | Automated escalation; deputy approver framework | Delayed submission; non-compliance |
| **Poor version control** | Multiple versions of the same report in circulation | Centralised report repository; version numbering | Confusion; potential submission of incorrect version |
| **Inadequate documentation** | Failure to document data sources and assumptions | Standardised documentation template; QA review | Audit findings; inability to reproduce report |

---

## 8. POST-SUBMISSION PROCEDURES

### 8.1 Submission Confirmation

Upon submission of any regulatory report:

(a) Obtain and retain proof of submission (screenshot, email confirmation, system receipt);
(b) Record the submission in the Regulatory Reporting Register with:
   - Report type and reference number;
   - Submission date and time;
   - Submitting officer name;
   - BNM/NAFCC reference or receipt number;
   - Any system-generated confirmation code;
(c) File the proof of submission in the regulatory reporting archive;
(d) Notify the responsible Compliance Officer of successful submission.

### 8.2 Regulatory Response Management

If BNM or NAFCC responds to a submitted report:

(a) Log the response in the Regulatory Correspondence Register;
(b) Acknowledge receipt within 1 business day;
(c) Assess the nature of the response:
   - **Information request:** Prepare and submit response within the specified timeframe;
   - **Clarification request:** Provide clarification within 3 business days;
   - **Quality feedback:** Incorporate feedback into process improvement;
   - **Follow-up inquiry:** Escalate to MLRO; coordinate comprehensive response;
   - **Enquiry/Investigation:** Escalate immediately to MLRO and CRO;
(d) Maintain a complete record of all regulatory correspondence;
(e) Report significant regulatory responses to the BRC.

### 8.3 Error Correction

If an error is discovered in a submitted report:

(a) Assess the materiality of the error;
(b) For material errors:
   - Notify BNM/NAFCC immediately with details of the error;
   - Submit a corrected report or supplementary information within 5 business days;
   - Document the error and corrective action in the Error Log;
   - Report to the MLRO and include in quarterly BRC reporting;
(c) For immaterial errors:
   - Document in the Error Log;
   - Include correction in the next periodic submission where applicable;
   - Report trend analysis to the MLRO.

### 8.4 Regulatory Examination Preparation

When BNM conducts an AML/CFT examination or thematic review:

(a) The MLRO serves as the primary point of contact;
(b) A dedicated examination response team is assembled;
(c) All requested reports and data are compiled and quality-checked before submission;
(d) All regulatory reports filed during the examination period are subject to enhanced QA;
(e) Post-examination, all findings are documented in the Examination Findings Register;
(f) A remediation action plan is developed with clear timelines and accountability;
(g) Progress on remediation is reported monthly to the MLRO and quarterly to the BRC.

---

## 9. TECHNOLOGY AND AUTOMATION

### 9.1 RegIntel AI Platform Integration

The RegIntel AI platform provides the following regulatory reporting capabilities:

| Function | Capability |
|----------|------------|
| **Automated data extraction** | Scheduled extraction from CBS, SWIFT, and other source systems |
| **Data validation** | Automated validation rules for completeness, accuracy, and consistency |
| **Report generation** | Automated population of BNM report templates |
| **Workflow management** | Routing for review, approval, and submission |
| **Deadline tracking** | Dashboard of upcoming deadlines with escalating alerts |
| **Submission interface** | Direct integration with goAML and BNM portals where APIs available |
| **Archive management** | Automated archiving of all submissions with retention management |
| **Management information** | Dashboards and analytics for regulatory reporting performance |

### 9.2 System Controls

(a) **Access control:** Role-based access to regulatory reporting functions;
(b) **Audit trail:** Complete audit trail of all data changes, report modifications, and submission actions;
(c) **Data integrity:** Checksums and digital signatures to ensure data integrity;
(d) **Backup and recovery:** Daily backups with tested recovery procedures;
(e) **Disaster recovery:** Business continuity plan ensuring regulatory reporting capability during system outages.

---

**END OF DOCUMENT**

*This document is confidential and proprietary to CIMB Bank Berhad. Unauthorized distribution, reproduction, or disclosure is strictly prohibited.*
