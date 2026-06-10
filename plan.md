# RegIntel AI for CIMB Bank Berhad — Master Plan

## Stage 1: Research (Parallel Sub-agents)
- **1A**: Research CIMB Bank Berhad (business profile, compliance needs, AML/KYC context, market position)
- **1B**: Research ASEAN/Malaysia regulatory landscape (Bank Negara Malaysia AML/CFT requirements, market data)
- **1C**: Research AWS Bedrock AgentCore + agentic architecture patterns for financial compliance

## Stage 2: Synthetic Data Generation (Parallel Sub-agents)
- **2A**: Generate synthetic customer data (200 Malaysian customers, realistic profiles)
- **2B**: Generate synthetic KYC documents, transaction data, case data, audit logs
- **2C**: Generate policy documents (AML Policy, KYC Policy, EDD SOP, STR SOP, etc.)

## Stage 3: Core Application Build (Sequential with parallel review)
- **3A**: Project scaffolding (GitHub-ready repo structure, config, requirements)
- **3B**: MCP Tool Server Layer (mock compliance tools with typed JSON outputs)
- **3C**: Multi-Agent Orchestration Layer (coordinator + 7 specialist agents)
- **3D**: RAG Knowledge Base + Internal Compliance KB Assistant
- **3E**: Streamlit Dashboard (7 screens: Investigation Console, Case Dashboard, Case Detail, KB Assistant, Reporting, Audit Logs, GLOE/Architecture)

## Stage 4: AWS Architecture & Governance
- **4A**: AWS architecture diagrams and deployment specs (Bedrock, AgentCore, Lambda, DynamoDB, Step Functions, CloudWatch, Cognito, EventBridge)
- **4B**: Governance framework (guardrails, HITL, audit trail, IAM roles)
- **4C**: GLOE lifecycle mapping document

## Stage 5: Documentation & Packaging
- **5A**: Business case document (market validation, CIMB-specific ROI)
- **5B**: README, deployment guide, evaluation suite
- **5C**: Final packaging for GitHub upload

## Deliverables
- `/mnt/agents/output/regintel-ai-cimb/` — Complete GitHub-ready repository
- Synthetic datasets (JSON/CSV)
- Policy documents (MD/PDF-ready)
- Streamlit app
- Architecture diagrams (text + mermaid)
- Business case + market validation document
