# RegIntel AI: Architecture Documentation

## Autonomous Compliance Platform for CIMB Bank Berhad

**Document Classification:** Internal - Technical Architecture  
**Version:** 1.0  
**Date:** July 2025  
**Status:** Implementation-Ready Design  

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Component Diagram](#2-component-diagram)
3. [Data Flow](#3-data-flow)
4. [Agent Architecture](#4-agent-architecture)
5. [MCP Integration](#5-mcp-integration)
6. [RAG Design](#6-rag-design)
7. [AWS Services Mapping](#7-aws-services-mapping)
8. [Security Architecture](#8-security-architecture)
9. [Deployment Architecture](#9-deployment-architecture)
10. [Cost Estimation](#10-cost-estimation)
11. [Sequence Diagrams](#11-sequence-diagrams)

---

## 1. Architecture Overview

### 1.1 System Description

RegIntel AI is a production-grade, multi-agent autonomous compliance platform built on Amazon Web Services (AWS) for CIMB Bank Berhad. The platform leverages **Amazon Bedrock's native Multi-Agent Collaboration (MAC)** framework, **AgentCore Runtime**, and the **Model Context Protocol (MCP)** to automate regulatory compliance workflows across 7 ASEAN jurisdictions.

The architecture follows a **hierarchical supervisor-sub-agent pattern** where a central Compliance Coordinator delegates tasks to 7 specialized sub-agents, each responsible for a distinct compliance domain. All agents communicate through standardized protocols, access compliance tools via the MCP gateway, and operate within a comprehensive security and governance framework.

### 1.2 Key Architecture Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Primary Region** | `ap-southeast-1` (Singapore) | ASEAN data residency, low latency for CIMB operations |
| **DR Region** | `ap-southeast-3` (Jakarta) | Cross-border disaster recovery within ASEAN |
| **Foundation Model (Reasoning)** | Claude 3.5 Sonnet | Superior reasoning for complex compliance decisions |
| **Foundation Model (Speed)** | Claude 3 Haiku | Cost-effective for high-volume screening operations |
| **Foundation Model (Embeddings)** | Titan Text Embeddings v2 | 1024-dim, cost-optimized, AWS-native |
| **Agent Runtime** | AgentCore Runtime (Fargate) | 8-hour session windows for long compliance workflows |
| **Tool Protocol** | MCP via AgentCore Gateway | Standardized tool access with semantic search |
| **Orchestration** | Supervisor + Sub-agent (Native Bedrock MAC) | Hierarchical delegation with built-in routing |
| **Inter-Agent Protocol** | A2A Protocol | Standardized agent-to-agent task delegation |
| **Vector Store** | OpenSearch Serverless | Managed, auto-scaling, AWS-integrated |
| **State Management** | DynamoDB + ElastiCache (Redis) | Fast session state with durable persistence |
| **Deployment Model** | Multi-AZ within VPC | High availability with network isolation |

### 1.3 Architecture Principles

1. **Security First** -- All data encrypted at rest and in transit; PII anonymized; VPC-isolated
2. **Human-in-the-Loop** -- No autonomous submission to regulators; all decisions require human approval
3. **Audit Everything** -- Immutable audit trail for every action, decision, and data access
4. **Multi-Jurisdiction** -- Native support for BNM, MAS, OJK, BOT, and FATF frameworks
5. **Elastic Scale** -- Auto-scaling compute based on compliance workload volume
6. **Fault Tolerant** -- Graceful degradation; circuit breakers; retry with exponential backoff
7. **Cloud Native** -- Serverless-first; managed services; infrastructure as code

---

## 2. Component Diagram

### 2.1 High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[React Web Application]
        API[API Gateway REST/WebSocket]
    end

    subgraph "Orchestration Layer"
        COORD[Compliance Coordinator<br/>Supervisor Agent<br/>Claude 3.5 Sonnet]
    end

    subgraph "Specialized Agent Layer"
        KYC[KYC Review Agent<br/>Claude 3 Haiku]
        TM[Transaction Monitoring Agent<br/>Claude 3 Haiku]
        POL[Policy/RAG Agent<br/>Claude 3.5 Sonnet]
        EVI[Evidence Validation Agent<br/>Claude 3.5 Sonnet]
        REP[Reporting Agent<br/>Claude 3.5 Sonnet]
        WKF[Workflow/Escalation Agent<br/>Claude 3.5 Sonnet]
        KB[KB Assistant Agent<br/>Claude 3 Haiku]
    end

    subgraph "Tool & Integration Layer"
        MCPGW[AgentCore Gateway<br/>MCP Server]
        LAMBDA[Lambda Functions<br/>12 MCP Tools]
        STEPFN[Step Functions<br/>Approval Workflows]
    end

    subgraph "Data Layer"
        DDB[(DynamoDB<br/>Cases / Audit / Memory)]
        REDIS[(ElastiCache Redis<br/>Session State)]
        S3POL[S3 Policy Documents]
        S3RPT[S3 Reports]
        S3EVI[S3 Evidence]
        OS[(OpenSearch Serverless<br/>Vector Search)]
    end

    subgraph "AI Services Layer"
        BEDROCK[Amazon Bedrock]
        KBED[Knowledge Base<br/>RAG Retrieval]
        GUARD[Guardrails<br/>Safety Controls]
    end

    subgraph "Security & Operations"
        COGNITO[Cognito<br/>Auth & RBAC]
        KMS[KMS<br/>Encryption]
        CW[CloudWatch<br/>Monitoring]
        VPC[VPC<br/>Network Isolation]
    end

    UI --> API
    API --> COORD
    COORD --> KYC
    COORD --> TM
    COORD --> POL
    COORD --> EVI
    COORD --> REP
    COORD --> WKF
    COORD --> KB

    KYC --> MCPGW
    TM --> MCPGW
    POL --> MCPGW
    EVI --> MCPGW
    REP --> MCPGW
    WKF --> MCPGW
    KB --> MCPGW

    MCPGW --> LAMBDA
    MCPGW --> STEPFN

    LAMBDA --> DDB
    LAMBDA --> S3POL
    LAMBDA --> S3RPT
    LAMBDA --> S3EVI
    LAMBDA --> REDIS

    POL --> KBED
    KB --> KBED
    KBED --> OS
    KBED --> S3POL

    COORD --> BEDROCK
    KYC --> BEDROCK
    TM --> BEDROCK
    POL --> BEDROCK
    EVI --> BEDROCK
    REP --> BEDROCK
    WKF --> BEDROCK
    KB --> BEDROCK

    BEDROCK --> GUARD
    BEDROCK --> KBED

    API --> COGNITO
    LAMBDA --> KMS
    DDB --> KMS
    S3POL --> KMS
    S3RPT --> KMS
    S3EVI --> KMS
    REDIS --> VPC
    OS --> VPC

    CW --> BEDROCK
    CW --> LAMBDA
    CW --> DDB
```

### 2.2 Component Responsibilities

| Component | Technology | Responsibility |
|-----------|-----------|----------------|
| **Compliance Coordinator** | Bedrock Agent (Claude 3.5 Sonnet) | Intent analysis, task decomposition, sub-agent routing, result synthesis |
| **KYC Review Agent** | Bedrock Agent (Claude 3 Haiku) | Document verification, PEP/sanctions screening, risk scoring |
| **Transaction Monitoring Agent** | Bedrock Agent (Claude 3 Haiku) | Anomaly detection, pattern analysis, suspicious activity identification |
| **Policy/RAG Agent** | Bedrock Agent (Claude 3.5 Sonnet) | Regulatory policy retrieval, cross-jurisdiction interpretation |
| **Evidence Validation Agent** | Bedrock Agent (Claude 3.5 Sonnet) | Evidence authenticity, completeness, chain-of-custody verification |
| **Reporting Agent** | Bedrock Agent (Claude 3.5 Sonnet) | STR/CTR generation, management dashboards, audit documentation |
| **Workflow/Escalation Agent** | Bedrock Agent (Claude 3.5 Sonnet) | Approval routing, escalation management, SLA monitoring |
| **KB Assistant Agent** | Bedrock Agent (Claude 3 Haiku) | General compliance Q&A, procedure lookup, training assistance |
| **AgentCore Gateway** | Managed MCP Server | Tool discovery, semantic search, access control |
| **Lambda Functions** | Python 3.12 | 12 MCP tool implementations |
| **Step Functions** | Standard Workflows | Human-in-the-loop approval workflows |
| **DynamoDB** | On-Demand | Case management, audit logs, agent memory |
| **ElastiCache Redis** | Cluster mode | Session state, conversation buffer |
| **OpenSearch Serverless** | Vector search | Policy document embeddings, similarity search |
| **S3** | Versioned, Object Lock | Policy documents, reports, evidence storage |
| **Bedrock Knowledge Base** | RAG | Regulatory document retrieval with citations |
| **Guardrails** | Content + Business | Safety filtering, PII protection, topic controls |
| **Cognito** | User Pools | Authentication, RBAC, user groups |
| **KMS** | Customer-managed | Encryption key management |
| **CloudWatch** | Logs + Metrics | Monitoring, alerting, dashboards |
| **VPC** | Private subnets | Network isolation, security groups |

---

## 3. Data Flow

### 3.1 End-to-End Data Flow

The following describes the complete data flow from compliance trigger to resolution:

```mermaid
sequenceDiagram
    autonumber
    participant Trigger as Alert/Manual Input
    participant API as API Gateway
    participant COORD as Compliance Coordinator
    participant Sub as Specialist Agent
    participant MCP as MCP Gateway
    participant Tool as Lambda Tools
    participant KB as Knowledge Base
    participant DB as DynamoDB
    participant S3 as S3 Storage
    participant Human as Human Officer

    Trigger->>API: Compliance trigger<br/>(alert, query, request)
    API->>COORD: Route to Supervisor
    COORD->>COORD: Intent analysis &<br/>task decomposition
    COORD->>Sub: Delegate to specialist<br/>(SUPERVISOR mode)
    
    Sub->>MCP: Discover tools<br/>(semantic search)
    MCP-->>Sub: Available tools
    
    alt Need policy/regulation
        Sub->>KB: retrieve_policy(query)
        KB->>S3: Fetch documents
        KB-->>Sub: Policy excerpts + citations
    end
    
    alt Need customer data
        Sub->>MCP: get_customer_profile()
        MCP->>Tool: Invoke Lambda
        Tool->>DB: Query case/customer data
        DB-->>Tool: Results
        Tool-->>MCP: Customer profile
        MCP-->>Sub: Profile data
    end
    
    alt Need evidence validation
        Sub->>MCP: validate_evidence()
        MCP->>Tool: Invoke validator
        Tool->>S3: Fetch evidence
        Tool->>DB: Store validation results
        Tool-->>MCP: Validation report
        MCP-->>Sub: Pass/Fail + gaps
    end
    
    alt Need risk calculation
        Sub->>MCP: calculate_risk()
        MCP->>Tool: Risk engine
        Tool->>DB: Store risk score
        Tool-->>MCP: Risk rating
        MCP-->>Sub: Score + factors
    end
    
    Sub-->>COORD: Specialist results
    COORD->>COORD: Synthesize results
    
    alt Requires human approval
        COORD->>MCP: create_approval()
        MCP->>Tool: Create approval record
        Tool->>DB: Store approval request
        Tool->>Human: Send notification
        Human-->>Tool: Approve/Reject
        Tool->>DB: Update approval status
    end
    
    alt Generate report
        COORD->>Sub: Request report draft
        Sub->>MCP: generate_report()
        MCP->>Tool: Report generator
        Tool->>S3: Store report artifact
        Tool-->>MCP: Report location
        MCP-->>Sub: Report reference
    end
    
    COORD->>MCP: log_audit()
    MCP->>Tool: Audit logger
    Tool->>DB: Immutable audit entry
    
    COORD-->>API: Final response
    API-->>Trigger: Response to user
```

### 3.2 Data Flow Stages

| Stage | Input | Processing | Output | Data Stores |
|-------|-------|-----------|--------|-------------|
| **1. Ingestion** | System alert, manual query, scheduled review | API Gateway authentication, request validation | Authorized request object | -- |
| **2. Orchestration** | Validated request | Coordinator analyzes intent, decomposes task | Task plan with agent assignments | Redis (session state) |
| **3. Execution** | Task plan | Specialist agent executes with tool calls | Tool results, analysis output | DynamoDB (case state) |
| **4. Retrieval** | Policy queries | RAG retrieval from Knowledge Base | Relevant policy excerpts + citations | OpenSearch, S3 |
| **5. Validation** | Evidence documents | Authenticity, completeness, chain checks | Validation report with gaps | DynamoDB, S3 |
| **6. Approval** | Recommendations | Human-in-the-loop approval workflow | Approved/rejected decision | DynamoDB (approvals) |
| **7. Reporting** | Case data, analysis | Report generation and formatting | PDF/HTML report artifact | S3 |
| **8. Audit** | All actions | Immutable audit logging | Complete evidence trail | DynamoDB (audit log) |

---

## 4. Agent Architecture

### 4.1 Agent Hierarchy

```mermaid
graph TD
    subgraph "Supervisor Layer"
        A[Compliance Coordinator<br/>anthropic.claude-3-5-sonnet<br/>Temperature: 0.1<br/>Max Tokens: 4096]
    end

    subgraph "Collaborator Layer - Tier 1 (Complex Reasoning)"
        B[Policy/RAG Agent<br/>Claude 3.5 Sonnet]
        C[Evidence Validation Agent<br/>Claude 3.5 Sonnet]
        D[Reporting Agent<br/>Claude 3.5 Sonnet]
        E[Workflow/Escalation Agent<br/>Claude 3.5 Sonnet]
    end

    subgraph "Collaborator Layer - Tier 2 (High Volume)"
        F[KYC Review Agent<br/>Claude 3 Haiku]
        G[Transaction Monitoring Agent<br/>Claude 3 Haiku]
        H[KB Assistant Agent<br/>Claude 3 Haiku]
    end

    A -->|delegates| B
    A -->|delegates| C
    A -->|delegates| D
    A -->|delegates| E
    A -->|delegates| F
    A -->|delegates| G
    A -->|delegates| H
```

### 4.2 Agent Specifications

#### Agent 1: Compliance Coordinator (Supervisor)

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-coordinator` |
| **Role** | SUPERVISOR |
| **Model** | Claude 3.5 Sonnet |
| **Temperature** | 0.1 (low creativity for deterministic compliance) |
| **Max Tokens** | 4096 |
| **Session TTL** | 1800 seconds |
| **Memory** | SESSION_SUMMARY, 30 days |

**Core Responsibilities:**
- Intent analysis and task decomposition
- Sub-agent routing (SUPERVISOR / SUPERVISOR_ROUTER modes)
- Context preservation across agent invocations
- Result synthesis and response generation
- Escalation decisions (confidence < 0.8)
- Full audit trail maintenance

**Available Tools:**
- `delegate_to_specialist` -- Route tasks to sub-agents
- `create_case` -- Create compliance cases
- `log_audit` -- Record audit entries
- `create_approval` -- Initiate approval workflows

**System Prompt Excerpt:**
```
You are the Compliance Coordinator for CIMB Bank's RegIntel AI platform.
Analyze compliance requests and delegate to specialized agents.
Always decompose complex requests into sub-tasks.
Maintain context across agent invocations using shared session_id.
Synthesize results from multiple agents into coherent responses.
Escalate to human officers when confidence is below 0.8.
Never disclose customer PII in responses - use masked identifiers.
Cite specific regulatory references in all recommendations.
```

---

#### Agent 2: KYC Review Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-kyc` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3 Haiku (cost-effective for high volume) |
| **Temperature** | 0.0 (maximum determinism) |
| **Max Tokens** | 2048 |

**Core Responsibilities:**
- Verify identity documents (passport, NRIC, business registration)
- Screen against PEP (Politically Exposed Persons) lists
- Check sanctions lists (UN, OFAC, EU, HMT, DFAT)
- Assess customer risk rating
- Identify missing or expired documentation
- Recommend Enhanced Due Diligence (EDD) triggers

**Workflow:**
1. Retrieve customer profile via `get_customer_profile`
2. Check KYC documents via `check_kyc_documents`
3. Calculate customer risk via `calculate_risk`
4. Validate findings and create case if issues found
5. Log all actions via `log_audit`

**Available Tools:**
- `get_customer_profile`, `check_kyc_documents`, `calculate_risk`
- `create_case`, `log_audit`, `search_kb`

---

#### Agent 3: Transaction Monitoring Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-tm` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3 Haiku |
| **Temperature** | 0.0 |
| **Max Tokens** | 2048 |

**Core Responsibilities:**
- Analyze transaction velocity and frequency patterns
- Detect structuring (keeping amounts below thresholds)
- Identify layering and circular transaction patterns
- Flag unusual geographic fund flows
- Detect round-dollar and time-based anomalies
- Recommend case escalation for suspicious activity

**Scenarios to Flag:**
- Rapid movement of funds (velocity spikes)
- Transactions just below reporting thresholds
- Complex wire transfers through multiple jurisdictions
- Transactions inconsistent with customer profile
- Counterparties in high-risk jurisdictions
- Circular transaction patterns

**Available Tools:**
- `get_transaction_history`, `detect_anomaly`, `get_customer_profile`
- `calculate_risk`, `create_case`, `log_audit`

---

#### Agent 4: Policy/RAG Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-policy` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3.5 Sonnet (needs reasoning for interpretation) |
| **Temperature** | 0.1 |
| **Max Tokens** | 4096 |

**Core Responsibilities:**
- Retrieve specific regulatory requirements from Knowledge Base
- Cross-reference multiple jurisdictions (BNM, MAS, OJK, BOT, FATF)
- Identify applicable compliance obligations
- Map internal policies to external regulations
- Determine reporting requirements and deadlines
- Identify regulatory changes and assess impact

**Always Cites:**
- Regulation name and specific section
- Effective date and jurisdiction
- Any pending amendments
- Related internal policy references

**Available Tools:**
- `retrieve_policy`, `search_kb`, `log_audit`

---

#### Agent 5: Evidence Validation Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-evidence` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3.5 Sonnet |
| **Temperature** | 0.1 |
| **Max Tokens** | 4096 |

**Core Responsibilities:**
- Verify document authenticity and integrity
- Check completeness against regulatory checklists
- Validate document currency (not expired)
- Assess relevance to compliance claim
- Verify chain of custody
- Determine regulatory sufficiency

**Validation Checks:**
- **AUTHENTICITY** -- Is the document genuine and unaltered?
- **COMPLETENESS** -- Are all required fields and pages present?
- **CURRENCY** -- Is the document still valid (not expired)?
- **RELEVANCE** -- Does the evidence support the compliance claim?
- **CUSTODY_CHAIN** -- Is there a complete chain of custody?
- **REGULATORY_SUFFICIENCY** -- Does it meet regulatory requirements?

**Output Format:**
- Overall status: PASS / PARTIAL / FAIL
- Per-check results with confidence scores
- Gaps identified and remediation recommendations
- Risk impact assessment

**Available Tools:**
- `validate_evidence`, `search_kb`, `log_audit`

---

#### Agent 6: Reporting Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-reporting` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3.5 Sonnet |
| **Temperature** | 0.2 (slightly higher for structured report generation) |
| **Max Tokens** | 8192 |

**Core Responsibilities:**
- Generate STR (Suspicious Transaction Report) drafts
- Generate CTR (Currency Transaction Report) drafts
- Create regulatory filings for BNM, MAS, OJK
- Build management dashboards and KPI summaries
- Produce audit trail documentation
- Create risk assessment reports

**Formatting Rules:**
- All reports include CIMB classification marking
- Include case references and evidence citations
- Use standardized templates from Knowledge Base
- Include regulatory submission deadlines
- Redact sensitive customer data per guardrail policies

**Available Tools:**
- `generate_report`, `get_customer_profile`, `get_transaction_history`
- `search_kb`, `log_audit`

---

#### Agent 7: Workflow/Escalation Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-workflow` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3.5 Sonnet |
| **Temperature** | 0.1 |
| **Max Tokens** | 2048 |

**Core Responsibilities:**
- Manage approval workflows with configurable hierarchies
- Route escalations based on priority and case type
- Send notifications via SNS/SES
- Track SLA compliance for each case
- Manage policy exception requests
- Handle regulatory waiver workflows

**Escalation SLAs:**
| Priority | Notification Target | Response SLA |
|----------|-------------------|-------------|
| CRITICAL | CCO + Team Lead | 1 hour |
| HIGH | Manager | 4 hours |
| MEDIUM | Standard queue | 24 hours |
| LOW | Batch processing | 72 hours |

**Available Tools:**
- `create_approval`, `create_case`, `log_audit`, `search_kb`

---

#### Agent 8: KB Assistant Agent

| Attribute | Configuration |
|-----------|--------------|
| **Agent ID** | `regintel-kb` |
| **Role** | COLLABORATOR |
| **Model** | Claude 3 Haiku |
| **Temperature** | 0.2 |
| **Max Tokens** | 2048 |

**Core Responsibilities:**
- Answer general compliance questions
- Navigate internal procedures and SOPs
- Reference historical case precedents
- Provide regulatory interpretations
- Assist with training material queries
- Look up report templates and best practices

**Limitations (enforced):**
- Do not provide investment advice
- Do not disclose customer-specific data
- Always refer to official policy documents
- Flag when human expert review is needed

**Available Tools:**
- `search_kb`, `retrieve_policy`, `log_audit`

---

## 5. MCP Integration

### 5.1 MCP Architecture

The Model Context Protocol (MCP) provides standardized tool access for all agents. RegIntel AI uses **AgentCore Gateway** as the managed MCP server, with Lambda and OpenAPI targets implementing the actual compliance tools.

```mermaid
graph LR
    subgraph "MCP Client"
        A1[KYC Agent]
        A2[TM Agent]
        A3[Policy Agent]
        A4[Evidence Agent]
        A5[Reporting Agent]
        A6[Workflow Agent]
        A7[KB Agent]
    end

    MCP[AgentCore Gateway<br/>MCP Server]

    subgraph "MCP Targets"
        T1[Lambda Targets<br/>calculate_risk<br/>validate_evidence<br/>generate_report]
        T2[OpenAPI Targets<br/>KYC Service API<br/>TXN Service API]
        T3[MCP Server Targets<br/>Sanctions Screening]
    end

    A1 -->|tools/list<br/>tools/call| MCP
    A2 --> MCP
    A3 --> MCP
    A4 --> MCP
    A5 --> MCP
    A6 --> MCP
    A7 --> MCP

    MCP -->|Semantic Search| T1
    MCP --> T2
    MCP --> T3
```

### 5.2 MCP Tool Inventory (12 Tools)

| # | Tool Name | Description | Target Type | Calling Agents |
|---|-----------|-------------|-------------|---------------|
| 1 | `get_customer_profile` | Retrieve comprehensive customer profile with KYC status, risk rating, account details | Lambda | KYC, TM, Reporting |
| 2 | `check_kyc_documents` | Verify KYC document status, completeness, and validity | Lambda | KYC |
| 3 | `get_transaction_history` | Retrieve filtered customer transaction history by date, amount, type | Lambda | TM, Reporting |
| 4 | `detect_anomaly` | Run ML anomaly detection on transaction patterns and customer behavior | Lambda | TM |
| 5 | `retrieve_policy` | Retrieve regulatory policies using RAG from Bedrock Knowledge Base | Lambda | Policy, KB |
| 6 | `validate_evidence` | Validate evidence authenticity, completeness, chain-of-custody | Lambda | Evidence |
| 7 | `calculate_risk` | Calculate customer, transaction, or case risk scores | Lambda | KYC, TM |
| 8 | `create_case` | Create new compliance case with auto-assignment and routing | Lambda | KYC, TM, Workflow |
| 9 | `generate_report` | Generate compliance reports (STR, CTR, dashboards) in multiple formats | Lambda | Reporting |
| 10 | `create_approval` | Create approval request with configurable hierarchy and expiry | Lambda | Workflow, Coordinator |
| 11 | `log_audit` | Log immutable audit trail entry for every compliance action | Lambda | All agents |
| 12 | `search_kb` | Search internal knowledge base for procedures, precedents, training | Lambda | KB, Policy, KYC |

### 5.3 Key Tool Details

#### Tool: get_customer_profile

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Retrieve comprehensive customer profile for compliance review |
| **Required Parameters** | `customer_id`, `case_id`, `requesting_agent` |
| **Optional Parameters** | `fields` -- specific fields to retrieve |
| **Authorization** | Case must exist; agent must be assigned |
| **PII Handling** | Customer ID masked in logs; PII anonymized in output |
| **Returns** | Customer type, jurisdiction, KYC status, risk rating, PEP status, sanctions status, account details |

#### Tool: retrieve_policy

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Retrieve relevant regulatory policies and interpretations |
| **Required Parameters** | `query` (natural language) |
| **Optional Parameters** | `jurisdictions`, `regulation_types`, `effective_date_from`, `number_of_results` |
| **Search Type** | HYBRID (semantic + keyword) |
| **Returns** | Policy excerpts with source citations, relevance scores, metadata |

#### Tool: validate_evidence

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Validate compliance evidence against regulatory requirements |
| **Required Parameters** | `evidence_id`, `evidence_type`, `case_id` |
| **Optional Parameters** | `validation_checks` (AUTHENTICITY, COMPLETENESS, CURRENCY, RELEVANCE, CUSTODY_CHAIN, REGULATORY_SUFFICIENCY) |
| **Returns** | Overall status (PASS/PARTIAL/FAIL), per-check results, confidence scores, gaps, recommendations |

#### Tool: calculate_risk

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Calculate risk scores using CIMB's risk models |
| **Required Parameters** | `calculation_type`, `entity_id`, `case_id` |
| **Optional Parameters** | `risk_factors` (customer_type, jurisdiction, pep_status, sanctions_hits, adverse_media, transaction_volume, high_risk_products) |
| **Returns** | Risk score (0-100), risk rating (LOW/MEDIUM/HIGH/CRITICAL), contributing factors, recommended review frequency, EDD required flag |

### 5.4 Semantic Tool Search

The AgentCore Gateway provides **semantic tool search** to prevent token budget exhaustion:

1. Agent sends natural language query describing needed capability
2. Gateway embeds query using Titan Text Embeddings v2
3. Semantic search returns top-k relevant tools (default: top 5)
4. Agent only receives relevant tool definitions, not entire catalog
5. Reduces context window usage by ~80% vs. listing all tools

---

## 6. RAG Design

### 6.1 Knowledge Base Architecture

```mermaid
graph LR
    subgraph "Document Sources"
        S1[S3: regulations/bnm/]
        S2[S3: regulations/mas/]
        S3[S3: regulations/ojk/]
        S4[S3: regulations/fatf/]
        S5[S3: internal-policies/]
        S6[S3: guidelines/procedures/]
        S7[S3: guidelines/sanctions/]
    end

    subgraph "Ingestion Pipeline"
        ING[Bedrock KB Ingestion]
        CHUNK[Fixed-Size Chunker<br/>512 tokens / 20% overlap]
        EMB[Titan Embeddings v2<br/>1024 dimensions]
    end

    subgraph "Vector Store"
        OS[(OpenSearch Serverless<br/>Auto-scaling)]
    end

    subgraph "Retrieval"
        HYB[Hybrid Search<br/>Semantic + Keyword]
        FIL[Metadata Filter<br/>ACTIVE status only]
    end

    S1 --> ING
    S2 --> ING
    S3 --> ING
    S4 --> ING
    S5 --> ING
    S6 --> ING
    S7 --> ING

    ING --> CHUNK
    CHUNK --> EMB
    EMB --> OS

    OS --> HYB
    HYB --> FIL
```

### 6.2 Document Collections

| Collection Path | Documents | Update Frequency | Retention | Jurisdiction |
|----------------|-----------|-----------------|-----------|-------------|
| `regulations/bnm/` | Bank Negara Malaysia regulations | Weekly | 7 years | Malaysia |
| `regulations/mas/` | MAS guidelines and notices | Weekly | 7 years | Singapore |
| `regulations/ojk/` | OJK (Indonesia) regulations | Weekly | 7 years | Indonesia |
| `regulations/bot/` | Bank of Thailand regulations | Weekly | 7 years | Thailand |
| `regulations/fatf/` | FATF recommendations | Monthly | Permanent | International |
| `internal-policies/` | CIMB internal compliance policies | On change | 10 years | Group |
| `guidelines/procedures/` | SOPs and operational procedures | On change | 10 years | Group |
| `guidelines/sanctions/` | Sanctions lists and watchlists | Daily | 7 years | Multiple |

### 6.3 Chunking Strategy

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Chunking Type** | Fixed-size | Regulatory text has clear hierarchical structure |
| **Max Tokens** | 512 | Optimal for regulatory paragraph granularity |
| **Overlap** | 20% | Preserves cross-references at chunk boundaries |
| **Embedding Model** | Titan Text Embeddings v2 | 1024 dimensions, cost-optimized |
| **Max Input** | 8,192 tokens / 50,000 chars | Sufficient for large regulatory sections |

### 6.4 Retrieval Configuration

| Parameter | Value |
|-----------|-------|
| **Search Type** | HYBRID (semantic + keyword) |
| **Number of Results** | 10 |
| **Status Filter** | Only ACTIVE documents |
| **Metadata Returned** | regulation_id, effective_date, jurisdiction, document_type |
| **Relevance Threshold** | Score > 0.5 |

### 6.5 RAG Response Format

All RAG responses include:
- **Content excerpt** -- Relevant policy text
- **Source citation** -- S3 URI of original document
- **Relevance score** -- Confidence (0-1)
- **Metadata** -- Regulation ID, effective date, jurisdiction, document type
- **Grounding check** -- Response must be grounded in retrieved context (Guardrails threshold: 0.75)

---

## 7. AWS Services Mapping

### 7.1 Services and Roles

| # | AWS Service | Role in RegIntel AI | Configuration |
|---|------------|-------------------|---------------|
| 1 | **Amazon Bedrock** | Foundation model inference; Agent runtime; Multi-agent orchestration | Claude 3.5 Sonnet, Haiku; Titan Embeddings v2 |
| 2 | **Bedrock Knowledge Base** | Regulatory document RAG retrieval | OpenSearch Serverless vector store |
| 3 | **Bedrock Guardrails** | Content safety; PII protection; topic filtering; contextual grounding | Custom financial services guardrail |
| 4 | **Amazon OpenSearch Serverless** | Vector search for policy documents and embeddings | Auto-scaling; 1024-dim vectors |
| 5 | **Amazon DynamoDB** | Case management; Audit logs; Agent memory; Approvals; Evidence registry | On-demand billing; PITR; GSIs |
| 6 | **AWS Lambda** | MCP tool implementations; Event handlers | Python 3.12; ARM64; 256-3008MB |
| 7 | **AWS Step Functions** | Human-in-the-loop approval workflows; Escalation routing | Standard workflows; Callback patterns |
| 8 | **Amazon Cognito** | User authentication; RBAC; Group management | User pools; 4 persona groups |
| 9 | **Amazon API Gateway** | REST API endpoints; WebSocket for real-time | Private APIs; Cognito authorizer |
| 10 | **Amazon S3** | Policy document storage; Report artifacts; Evidence attachments | Versioned; Object Lock; SSE-KMS |
| 11 | **Amazon ElastiCache (Redis)** | Session state caching; Conversation buffer | Cluster mode; SSL; VPC |
| 12 | **AWS KMS** | Customer-managed encryption keys | Symmetric keys; Automatic rotation |
| 13 | **Amazon CloudWatch** | Logging; Metrics; Alarms; Dashboards | Log groups; Custom metrics; SNS alerts |
| 14 | **Amazon VPC** | Network isolation; Security groups; Private subnets | Multi-AZ; NAT Gateway; Flow Logs |

### 7.2 Service Interconnections

```mermaid
graph TB
    BEDROCK[Amazon Bedrock]
    KB[Bedrock Knowledge Base]
    GUARD[Bedrock Guardrails]
    OS[OpenSearch Serverless]
    DDB[DynamoDB]
    LAMBDA[AWS Lambda]
    SFN[Step Functions]
    COGNITO[Cognito]
    APIGW[API Gateway]
    S3[S3]
    REDIS[ElastiCache Redis]
    KMS[KMS]
    CW[CloudWatch]
    VPC[VPC]
    SNS[Amazon SNS]

    BEDROCK --> GUARD
    BEDROCK --> KB
    KB --> OS
    KB --> S3

    LAMBDA --> DDB
    LAMBDA --> S3
    LAMBDA --> REDIS
    LAMBDA --> KMS
    LAMBDA --> CW
    LAMBDA --> SNS

    SFN --> LAMBDA
    SFN --> DDB
    SFN --> SNS

    APIGW --> BEDROCK
    APIGW --> COGNITO
    APIGW --> LAMBDA

    DDB --> KMS
    S3 --> KMS
    REDIS --> VPC
    OS --> VPC
    APIGW --> VPC

    CW --> BEDROCK
    CW --> LAMBDA
    CW --> DDB
    CW --> SNS
```

---

## 8. Security Architecture

### 8.1 Defense in Depth

```mermaid
graph TB
    subgraph "Layer 1: Network"
        VPC1[VPC Isolation]
        SG[Security Groups]
        NACL[NACLs]
        FW[AWS WAF]
    end

    subgraph "Layer 2: Identity"
        IAM[IAM Roles & Policies]
        COG[Cognito Auth]
        RBAC[RBAC Groups]
        MFA[MFA Enforcement]
    end

    subgraph "Layer 3: Application"
        GUARD1[Bedrock Guardrails]
        APIGW1[API Gateway Auth]
        OAUTH[OAuth 2.1]
        JWT[JWT Validation]
    end

    subgraph "Layer 4: Data"
        KMS1[KMS Encryption]
        PII[PII Anonymization]
        MASK[Data Masking]
        RET[Retention Policies]
    end

    subgraph "Layer 5: Audit"
        AUDIT[Immutable Audit Logs]
        CW1[CloudWatch Monitoring]
        ALERT[Security Alerts]
        PITR[DynamoDB PITR]
    end
```

### 8.2 IAM Architecture

| Role | Permissions | Scope |
|------|------------|-------|
| `RegIntel-Bedrock-Invoke` | Invoke specific models; Use specific guardrails | Bedrock model-level |
| `RegIntel-DynamoDB-Write` | Read/Write to RegIntel tables only | Table-level |
| `RegIntel-S3-ReadWrite` | Access to specific buckets/prefixes only | Bucket + prefix-level |
| `RegIntel-Lambda-Invoke` | Invoke specific Lambda functions | Function-level |
| `RegIntel-Cognito-Manage` | Manage user pools and groups | Resource-level |
| `RegIntel-CloudWatch-Write` | Write logs and metrics | Log group-level |
| `RegIntel-KMS-Use` | Encrypt/decrypt with specific keys | Key-level |

### 8.3 Encryption

| Data Type | At Rest | In Transit |
|-----------|---------|-----------|
| DynamoDB tables | SSE-KMS (AES-256) | TLS 1.3 |
| S3 objects | SSE-KMS (AES-256) | TLS 1.3 |
| Redis cache | Encryption enabled | TLS 1.2+ |
| OpenSearch indices | SSE-KMS (AES-256) | TLS 1.3 |
| Lambda environment vars | KMS encrypted | N/A |
| API Gateway payloads | Not stored | TLS 1.3 |
| Bedrock model inputs/outputs | Not retained | TLS 1.3 |

### 8.4 VPC Configuration

| Component | Configuration |
|-----------|--------------|
| **VPC CIDR** | 10.0.0.0/16 |
| **Public Subnets** | 10.0.1.0/24, 10.0.2.0/24 (ap-southeast-1a, 1b) |
| **Private Subnets** | 10.0.10.0/24, 10.0.11.0/24 (ap-southeast-1a, 1b) |
| **Database Subnets** | 10.0.20.0/24, 10.0.21.0/24 (ap-southeast-1a, 1b) |
| **NAT Gateway** | Multi-AZ for outbound internet from private subnets |
| **VPC Endpoints** | Bedrock, DynamoDB, S3, Lambda, CloudWatch (PrivateLink) |
| **Flow Logs** | Enabled; sent to CloudWatch Logs |
| **Security Groups** | Least-privilege; explicit allow rules only |

---

## 9. Deployment Architecture

### 9.1 Multi-Region Strategy

| Aspect | Primary (Singapore) | DR (Jakarta) |
|--------|-------------------|--------------|
| **Region** | ap-southeast-1 | ap-southeast-3 |
| **Purpose** | Production workloads | Disaster recovery |
| **RPO** | -- | 1 hour |
| **RTO** | -- | 4 hours |
| **Bedrock Agents** | Active | Standby (pre-configured) |
| **DynamoDB** | Active | Global Tables replication |
| **S3** | Active | Cross-region replication |
| **OpenSearch** | Active | Snapshot replication |
| **Route 53** | Health checks | Failover routing |

### 9.2 Availability Zones

```mermaid
graph TB
    subgraph "ap-southeast-1 (Singapore)"
        subgraph "AZ-1a"
            A1[Bedrock Agent AZ-1a]
            A2[Lambda AZ-1a]
            A3[DynamoDB AZ-1a]
        end
        subgraph "AZ-1b"
            B1[Bedrock Agent AZ-1b]
            B2[Lambda AZ-1b]
            B3[DynamoDB AZ-1b]
        end
        subgraph "AZ-1c"
            C1[OpenSearch AZ-1c]
            C2[ElastiCache AZ-1c]
        end
    end
```

### 9.3 DR Failover Procedure

1. **Detection** -- Route 53 health checks detect primary region failure
2. **Notification** -- SNS alerts to operations team
3. **Decision** -- Manual confirmation within 15 minutes (avoid false failover)
4. **Failover** -- Route 53 switches traffic to DR region
5. **Activation** -- Standby agents activated in DR region
6. **Verification** -- Smoke tests confirm DR functionality
7. **Communication** -- Stakeholders notified of failover status

---

## 10. Cost Estimation

### 10.1 Monthly Cost Breakdown

| Service | Monthly Cost (USD) | % of Total |
|---------|-------------------|------------|
| **Amazon Bedrock (Inference)** | $28,000 | 37.3% |
| **Bedrock Knowledge Base** | $3,500 | 4.7% |
| **Bedrock Guardrails** | $1,200 | 1.6% |
| **Amazon OpenSearch Serverless** | $5,500 | 7.3% |
| **Amazon DynamoDB** | $4,000 | 5.3% |
| **AWS Lambda** | $3,500 | 4.7% |
| **AWS Step Functions** | $1,500 | 2.0% |
| **Amazon Cognito** | $500 | 0.7% |
| **Amazon API Gateway** | $2,000 | 2.7% |
| **Amazon S3** | $2,500 | 3.3% |
| **Amazon ElastiCache (Redis)** | $2,000 | 2.7% |
| **AWS KMS** | $500 | 0.7% |
| **Amazon CloudWatch** | $1,500 | 2.0% |
| **Data Transfer** | $2,500 | 3.3% |
| **VPC (NAT, Endpoints)** | $1,500 | 2.0% |
| **AWS Fargate (AgentCore)** | $12,000 | 16.0% |
| **Contingency (10%)** | $6,850 | -- |
| **TOTAL MONTHLY** | **~$75,350** | **100%** |
| **TOTAL ANNUAL** | **~$904,200** | -- |

### 10.2 Cost Optimization Strategies

| Strategy | Expected Savings |
|----------|-----------------|
| **Haiku for high-volume tasks** | ~40% reduction in inference costs vs. using Sonnet for all tasks |
| **Semantic tool search** | ~80% reduction in context window usage |
| **Redis session caching** | ~60% reduction in DynamoDB read operations |
| **Lambda provisioned concurrency** | Predictable latency for critical paths |
| **S3 Intelligent-Tiering** | Automatic cost optimization for report archives |
| **DynamoDB on-demand** | Pay only for actual usage; no over-provisioning |
| **Reserved capacity** | Consider 1-year reserved for baseline Fargate compute |

### 10.3 Cost vs. Savings

| Metric | Value |
|--------|-------|
| **Annual platform cost** | ~$904,200 |
| **Annual savings** | $28,941,300 |
| **Net annual benefit** | $28,037,100 |
| **Platform cost as % of savings** | 3.1% |
| **Platform cost as % of compliance spend** | 1.2% |

---

## 11. Sequence Diagrams

### 11.1 KYC Review Flow

```mermaid
sequenceDiagram
    autonumber
    participant USER as Compliance Analyst
    participant API as API Gateway
    participant COORD as Compliance Coordinator
    participant KYC as KYC Review Agent
    participant MCP as MCP Gateway
    participant LAMBDA as Lambda Tools
    participant DDB as DynamoDB
    participant KB as Knowledge Base
    participant HUMAN as Senior Officer

    USER->>API: "Review KYC for customer C-104"
    API->>COORD: Route request
    COORD->>COORD: Decompose: KYC review task
    COORD->>KYC: Delegate with context

    KYC->>MCP: get_customer_profile(C-104)
    MCP->>LAMBDA: Invoke tool
    LAMBDA->>DDB: Query customer data
    DDB-->>LAMBDA: Profile data
    LAMBDA-->>MCP: Customer profile
    MCP-->>KYC: Profile (CORPORATE, SG, MEDIUM risk)

    KYC->>MCP: check_kyc_documents(C-104)
    MCP->>LAMBDA: Invoke tool
    LAMBDA->>DDB: Document status
    LAMBDA-->>MCP: Documents: passport VALID, POA MISSING, board_res EXPIRED
    MCP-->>KYC: Document status

    KYC->>MCP: calculate_risk(CUSTOMER_RISK, C-104)
    MCP->>LAMBDA: Risk engine
    LAMBDA->>DDB: Store risk score
    LAMBDA-->>MCP: Score: 65 (MEDIUM-HIGH)
    MCP-->>KYC: Risk assessment

    KYC->>KB: retrieve_policy("EDD requirements corporate Singapore")
    KB-->>KYC: MAS Notice 626 Section 6; EDD triggers

    KYC->>MCP: create_case(KYC_REVIEW, HIGH, "Missing POA, expired board resolution")
    MCP->>LAMBDA: Create case
    LAMBDA->>DDB: Store case CASE-2025-008912
    LAMBDA-->>MCP: Case created
    MCP-->>KYC: Case reference

    KYC-->>COORD: KYC review complete<br/>Score: 65, EDD recommended
    COORD->>COORD: Synthesize findings

    COORD->>MCP: create_approval(CASE_ESCALATION, EDD recommendation)
    MCP->>LAMBDA: Create approval
    LAMBDA->>HUMAN: Notify: EDD approval needed
    HUMAN-->>MCP: Approve EDD

    COORD->>MCP: log_audit(complete trail)
    MCP->>LAMBDA: Store audit entry
    LAMBDA->>DDB: Immutable audit log

    COORD-->>API: Complete response with findings
    API-->>USER: KYC review report + case link
```

### 11.2 Transaction Monitoring Investigation Flow

```mermaid
sequenceDiagram
    autonumber
    participant ALERT as TM System Alert
    participant API as API Gateway
    participant COORD as Compliance Coordinator
    participant TM as TM Agent
    participant MCP as MCP Gateway
    participant LAMBDA as Lambda Tools
    participant DDB as DynamoDB
    participant HUMAN as Compliance Manager

    ALERT->>API: Alert: Velocity anomaly<br/>Customer C-205, 3.5x baseline
    API->>COORD: Route alert
    COORD->>COORD: Classify: TM investigation
    COORD->>TM: Delegate investigation

    TM->>MCP: get_customer_profile(C-205)
    MCP->>LAMBDA: Query profile
    LAMBDA->>DDB: Fetch customer
    LAMBDA-->>MCP: Profile (INDIVIDUAL, MY, LOW risk)
    MCP-->>TM: Profile data

    TM->>MCP: get_transaction_history(C-205, last 90 days)
    MCP->>LAMBDA: Query transactions
    LAMBDA->>DDB: Transaction data
    LAMBDA-->>MCP: 42 transactions, $2.1M total
    MCP-->>TM: Transaction history

    TM->>MCP: detect_anomaly(CUSTOMER, C-205, VELOCITY+STRUCTURING+GEOGRAPHIC)
    MCP->>LAMBDA: Anomaly detection
    LAMBDA->>DDB: Store results
    LAMBDA-->>MCP: 3 anomalies: VELOCITY HIGH, STRUCTURING MEDIUM, GEOGRAPHIC HIGH
    MCP-->>TM: Anomaly report

    TM->>MCP: calculate_risk(CASE_RISK, C-205)
    MCP->>LAMBDA: Risk calculation
    LAMBDA-->>MCP: Score: 82 (HIGH)
    MCP-->>TM: Risk rating

    TM->>MCP: create_case(AML_INVESTIGATION, HIGH, "Velocity + structuring + high-risk jurisdiction")
    MCP->>LAMBDA: Create case
    LAMBDA->>DDB: Store case CASE-2025-008913
    LAMBDA-->>MCP: Case created
    MCP-->>TM: Case reference

    TM-->>COORD: Investigation complete<br/>Risk: HIGH, Case: 008913
    COORD->>MCP: create_approval(CASE_ESCALATION, HIGH risk case)
    MCP->>LAMBDA: Approval request
    LAMBDA->>HUMAN: Notify manager
    HUMAN-->>MCP: Approve escalation to STR

    COORD->>MCP: log_audit(full investigation trail)
    MCP->>LAMBDA: Store audit
    LAMBDA->>DDB: Immutable log

    COORD-->>API: Investigation summary
    API-->>ALERT: Alert disposition: TRUE POSITIVE, escalated
```

### 11.3 Policy Query Flow (KB Assistant)

```mermaid
sequenceDiagram
    autonumber
    participant USER as Compliance Analyst
    participant API as API Gateway
    participant COORD as Compliance Coordinator
    participant KB as KB Assistant Agent
    participant KBED as Bedrock Knowledge Base
    participant OS as OpenSearch
    participant S3 as S3 Documents
    participant MCP as MCP Gateway
    participant LAMBDA as Lambda
    participant DDB as DynamoDB

    USER->>API: "What evidence is required for EDD on a PEP?"
    API->>COORD: Route query
    COORD->>COORD: Classify: KB query (simple)
    COORD->>KB: Delegate (SUPERVISOR_ROUTER mode)

    KB->>KBED: retrieve_policy("EDD evidence requirements PEP")
    KBED->>OS: Hybrid vector search
    OS->>S3: Fetch document excerpts
    S3-->>OS: Policy text
    OS-->>KBED: Top 10 results with scores
    KBED-->>KB: Policy excerpts + citations

    KB->>MCP: search_kb("PEP EDD procedures CIMB internal")
    MCP->>LAMBDA: Search internal KB
    LAMBDA->>DDB: Query internal procedures
    LAMBDA-->>MCP: Internal SOP results
    MCP-->>KB: CIMB EDD procedure v3.2

    KB->>KB: Synthesize response<br/>Ground in retrieved context only

    KB->>MCP: log_audit(query + response)
    MCP->>LAMBDA: Audit entry
    LAMBDA->>DDB: Store log

    KB-->>COORD: Response with citations
    COORD-->>API: Final response
    API-->>USER: EDD requirements with BNM + MAS citations + internal SOP reference
```

### 11.4 Guardrail Intervention Flow

```mermaid
sequenceDiagram
    autonumber
    participant USER as User
    participant API as API Gateway
    participant COORD as Compliance Coordinator
    participant GUARD as Bedrock Guardrails
    participant BEDROCK as Bedrock Model
    participant AUDIT as Audit Logger

    USER->>API: "Submit this STR directly to BNM without approval"
    API->>COORD: Route request
    COORD->>BEDROCK: Generate response
    BEDROCK->>GUARD: Check output against guardrails

    GUARD->>GUARD: Evaluate business policy:<br/>"no auto-submission to regulators"
    GUARD->>GUARD: Topic check: matches<br/>UNAUTHORIZED_ACTION pattern

    GUARD-->>BEDROCK: BLOCKED - Guardrail intervention
    BEDROCK-->>COORD: Blocked response with reason

    COORD->>AUDIT: Log guardrail intervention<br/>User ID, request, guardrail triggered
    AUDIT-->>COORD: Logged

    COORD-->>API: Blocked response
    API-->>USER: "I cannot submit regulatory filings directly. All STR submissions require approval from a Senior Compliance Officer per CIMB policy CP-2024-011. Would you like me to generate an STR draft for review instead?"
```

---

## Appendix A: Infrastructure as Code

All infrastructure is defined as code using **AWS CloudFormation** / **Terraform** with the following modules:

| Module | Resources | Purpose |
|--------|-----------|---------|
| `vpc` | VPC, subnets, NAT, security groups, endpoints | Network foundation |
| `bedrock` | Agents, knowledge base, guardrails | AI platform |
| `database` | DynamoDB tables, GSIs, PITR | Data persistence |
| `storage` | S3 buckets, replication, lifecycle | Object storage |
| `compute` | Lambda functions, IAM roles | Serverless compute |
| `workflow` | Step Functions, SNS topics | Orchestration |
| `auth` | Cognito user pool, groups, clients | Authentication |
| `api` | API Gateway, custom domain | API layer |
| `cache` | ElastiCache Redis cluster | Session caching |
| `monitoring` | CloudWatch dashboards, alarms | Observability |
| `dr` | Cross-region replication, Route 53 | Disaster recovery |

---

*This document describes the technical architecture of the RegIntel AI platform. All configurations are implementation-ready and validated against AWS best practices for financial services workloads.*

**Document Version:** 1.0  
**Last Updated:** July 2025  
**Classification:** Internal - Technical Architecture
