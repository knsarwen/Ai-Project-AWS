# RegIntel AI for CIMB Bank Berhad

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-blue.svg" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/AWS-Bedrock%20%7C%20DynamoDB%20%7C%20S3-orange.svg" alt="AWS">
  <img src="https://img.shields.io/badge/Framework-Streamlit%20%7C%20LangChain-red.svg" alt="Streamlit">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg" alt="Production Ready">
</p>

<p align="center">
  <b>Agentic AI-Powered Compliance & Regulatory Intelligence Platform</b><br>
  Built for CIMB Bank Berhad's Anti-Money Laundering (AML), KYC, and Regulatory Operations
</p>

---

## Overview

**RegIntel AI** is a next-generation, agentic AI platform purpose-built for CIMB Bank Berhad's compliance operations. It orchestrates multiple specialized AI agents via Amazon Bedrock to automate KYC reviews, transaction monitoring, regulatory reporting, policy interpretation, and audit trail management — all with enterprise-grade governance, human-in-the-loop controls, and full observability.

The platform leverages **Amazon Bedrock's multi-agent orchestration**, **Retrieval-Augmented Generation (RAG)** over internal policy documents, and **Model Context Protocol (MCP)** tool integration to deliver a step-change in compliance productivity while maintaining the highest standards of regulatory adherence.

---

## Key Features

### Intelligent Agent Ecosystem
| Agent | Capability |
|-------|-----------|
| **Coordinator Agent** | Orchestrates multi-agent workflows, routes tasks, and manages inter-agent communication |
| **KYC Review Agent** | Automates customer due diligence, document verification, and risk profiling |
| **Transaction Monitor Agent** | Real-time suspicious activity detection, pattern analysis, and anomaly flagging |
| **Policy RAG Agent** | Semantic search over BNM/CIMB policy documents with grounded, cited answers |
| **Evidence Validator Agent** | Cross-references evidence, validates data consistency, and detects gaps |
| **Reporting Agent** | Auto-generates regulatory reports (STR, CTR, SAR) with structured templates |
| **Workflow Agent** | Manages escalation paths, approval chains, and case lifecycle automation |
| **KB Assistant Agent** | Internal knowledge base Q&A for compliance officers |

### Enterprise Governance
- **Bedrock Guardrails** — Content filtering, PII redaction, denied topic blocking
- **Human-in-the-Loop (HITL)** — Approval gates for high-risk decisions
- **RBAC** — Role-based access control mapped to CIMB's compliance roles
- **Audit Logging** — Immutable audit trail for every agent action
- **Compliance Hooks** — Pre/post-action regulatory validation

### AWS-Native Architecture
- **Amazon Bedrock** — Foundation model inference with Claude 3.5 Sonnet
- **DynamoDB** — Case management, transaction records, audit logs
- **S3** — Document storage, evidence vault, knowledge base
- **Step Functions** — Orchestrated compliance workflows
- **Cognito** — Authentication and authorization
- **CloudWatch** — Observability, metrics, and alerting
- **EventBridge** — Real-time event-driven architecture

---

## Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        ST[Streamlit UI]
        APIG[API Gateway]
    end

    subgraph "Agent Orchestration Layer"
        COORD[Coordinator Agent]
        KYC[KYC Review Agent]
        TXN[Transaction Monitor Agent]
        RAG[Policy RAG Agent]
        EVI[Evidence Validator Agent]
        RPT[Reporting Agent]
        WF[Workflow Agent]
        KB[KB Assistant Agent]
    end

    subgraph "Governance Layer"
        GR[Bedrock Guardrails]
        HITL[Human-in-the-Loop]
        RBAC[RBAC Engine]
        AUDIT[Audit Logger]
        CH[Compliance Hooks]
    end

    subgraph "MCP Tool Layer"
        MCP[MCP Server]
        TOOLS[Tool Registry]
    end

    subgraph "AWS Services"
        BR[Amazon Bedrock]
        DDB[(DynamoDB)]
        S3[(S3)]
        SF[Step Functions]
        COG[Cognito]
        CW[CloudWatch]
        EB[EventBridge]
    end

    subgraph "Knowledge Layer"
        RAG_E[RAG Engine]
        EMB[Embedding Model]
        VDB[(FAISS)]
        POL[Policy Documents]
    end

    ST --> COORD
    APIG --> COORD
    COORD --> KYC & TXN & RAG & EVI & RPT & WF & KB
    KYC & TXN & RAG & EVI & RPT & WF & KB --> GR
    GR --> HITL
    GR --> CH
    HITL --> RBAC
    COORD & KYC & TXN & RAG & EVI & RPT & WF & KB --> AUDIT
    COORD --> MCP
    MCP --> TOOLS
    TOOLS --> BR & DDB & S3
    RAG --> RAG_E
    RAG_E --> EMB
    RAG_E --> VDB
    VDB --> POL
    KYC & TXN --> DDB
    EVI --> S3
    RPT --> S3
    WF --> SF
    ST --> COG
    AUDIT --> CW
    COORD --> EB
```

---

## Repository Structure

```
regintel-ai-cimb/
├── README.md                          # Project overview and setup guide
├── requirements.txt                   # Python dependencies
├── setup.py                          # Package installation
├── pyproject.toml                    # Modern Python project config
├── Makefile                          # Build automation
├── .env.example                      # Environment variable template
├── config/                           # Configuration files
│   ├── settings.py                   # Centralized app settings
│   ├── aws_config.yaml               # AWS service configurations
│   ├── agent_config.yaml             # Agent behavior configurations
│   └── guardrails.yaml             # Guardrail rules
├── src/                              # Core source code
│   ├── agents/                       # AI agent implementations
│   ├── mcp/                          # Model Context Protocol
│   ├── rag/                          # Retrieval-Augmented Generation
│   ├── models/                       # Pydantic data models
│   ├── core/                         # Core business logic
│   ├── governance/                   # Governance & compliance
│   ├── aws/                          # AWS service clients
│   └── utils/                        # Utility functions
├── app/                              # Streamlit application
│   ├── main.py                       # Entry point
│   ├── pages/                        # App pages
│   └── components/                   # Reusable UI components
├── infrastructure/                   # Infrastructure as Code
│   ├── terraform/                    # Terraform modules
│   ├── cloudformation/               # CloudFormation templates
│   ├── docker/                       # Container definitions
│   └── scripts/                      # Deployment scripts
├── tests/                            # Test suite
├── docs/                             # Documentation
├── scripts/                          # Utility scripts
├── data/                             # Synthetic data storage
├── knowledge_base/                   # Policy documents
└── evaluation/                       # Evaluation test cases
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- AWS CLI configured with appropriate credentials
- Docker (optional, for containerized deployment)

### Installation

```bash
# Clone the repository
git clone https://github.com/cimb-bank/regintel-ai.git
cd regintel-ai-cimb

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
make install

# Or manually:
pip install -r requirements.txt
pip install -e .

# Configure environment
cp .env.example .env
# Edit .env with your AWS credentials and settings

# Run the application
make run
```

### AWS Setup

```bash
# Set up AWS infrastructure
make deploy

# Or run the setup script directly
bash infrastructure/scripts/setup_aws.sh
```

---

## Demos

### Demo 1: Knowledge Base Assistant
> *"What are the enhanced due diligence requirements for PEPs under BNM guidelines?"*

The KB Assistant uses RAG to retrieve relevant BNM policy sections, synthesizes a comprehensive answer with inline citations, and highlights the specificEDD requirements for Politically Exposed Persons.

### Demo 2: Compliance Investigation Console
> *"Investigate alert #AL-2024-0847 for potential structuring"*

The Coordinator Agent orchestrates the Transaction Monitor, Evidence Validator, and Reporting Agents to analyze the alert, gather evidence from S3/DynamoDB, and produce a structured investigation summary with risk scoring.

### Demo 3: Regulatory Report Drafting
> *"Draft a Suspicious Transaction Report for case CS-2024-1123"*

The Reporting Agent auto-populates STR templates with case data, transaction history, risk indicators, and narrative generation — producing a BNM-ready report draft for compliance officer review.

See [DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) for the full walkthrough.

---

## Configuration

All configuration is managed through:
- **Environment variables** (`.env` file) — credentials, endpoints, secrets
- **YAML configs** (`config/*.yaml`) — agent behavior, guardrails, AWS settings
- **Pydantic Settings** (`config/settings.py`) — typed, validated configuration

See [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for detailed configuration options.

---

## Governance & Compliance

RegIntel AI is built with regulatory compliance as a first-class concern:

- **Pre-action compliance hooks** validate every agent decision against BNM guidelines
- **Bedrock Guardrails** prevent PII leakage, unauthorized advice, and off-topic responses
- **Human-in-the-loop gates** require approval for high-risk decisions (risk score > 0.7)
- **Immutable audit logging** captures every agent action with full provenance
- **Role-based access control** maps to CIMB's compliance team structure

See [GOVERNANCE_FRAMEWORK.md](docs/GOVERNANCE_FRAMEWORK.md) for the complete governance specification.

---

## Evaluation

The platform includes a comprehensive evaluation suite:

```bash
# Run evaluation suite
make evaluate

# Or directly:
python scripts/evaluate_agents.py
```

See [EVALUATION_SUITE.md](docs/EVALUATION_SUITE.md) for test scenarios and benchmarks.

---

## Documentation

| Document | Description |
|----------|-------------|
| [BUSINESS_CASE.md](docs/BUSINESS_CASE.md) | Business case, ROI analysis, and market validation |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Detailed architecture and design decisions |
| [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) | AWS deployment instructions |
| [GOVERNANCE_FRAMEWORK.md](docs/GOVERNANCE_FRAMEWORK.md) | Governance model and compliance controls |
| [GLOE_LIFECYCLE.md](docs/GLOE_LIFECYCLE.md) | GLOE lifecycle mapping for CIMB |
| [DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) | Demo walkthrough and scripts |
| [EVALUATION_SUITE.md](docs/EVALUATION_SUITE.md) | Evaluation test cases and expected outputs |
| [API_REFERENCE.md](docs/API_REFERENCE.md) | API documentation |

---

## Contributing

We welcome contributions from CIMB's engineering and compliance teams. Please see our contribution guidelines and ensure all changes include appropriate tests and documentation updates.

---

## Team

| Role | Responsibility |
|------|---------------|
| Compliance Product Owner | Business requirements and regulatory alignment |
| AI/ML Engineers | Agent development, model tuning, RAG pipeline |
| Platform Engineers | AWS infrastructure, CI/CD, observability |
| Security & Governance | Guardrails, RBAC, audit, compliance validation |
| QA & Evaluation | Test scenarios, benchmark suites, acceptance criteria |

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

Copyright (c) 2024 CIMB Bank Berhad / RegIntel AI. All rights reserved.

---

<p align="center">
  <i>RegIntel AI — Intelligence at the Speed of Compliance</i>
</p>
