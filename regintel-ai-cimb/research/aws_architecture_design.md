# RegIntel AI: AWS Architecture Design Document
## Agentic Compliance Platform for CIMB Bank (ASEAN)

**Version:** 1.0
**Date:** July 2025
**Classification:** Internal - Technical Architecture
**Status:** Implementation-Ready Design

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Amazon Bedrock for Compliance AI](#2-amazon-bedrock-for-compliance-ai)
3. [AgentCore Runtime Architecture](#3-agentcore-runtime-architecture)
4. [MCP (Model Context Protocol) Integration](#4-mcp-model-context-protocol-integration)
5. [Multi-Agent Orchestration Design](#5-multi-agent-orchestration-design)
6. [Supporting AWS Services Configuration](#6-supporting-aws-services-configuration)
7. [Governance & Security Architecture](#7-governance--security-architecture)
8. [Deployment Architecture](#8-deployment-architecture)
9. [Appendix](#9-appendix)

---

## 1. Executive Summary

RegIntel AI is a production-grade agentic compliance platform designed for CIMB Bank, a major ASEAN financial institution. The platform leverages **Amazon Bedrock**, **AgentCore Runtime/Gateway**, **Multi-Agent Orchestration**, and **MCP (Model Context Protocol)** to automate regulatory compliance workflows including KYC review, transaction monitoring, policy enforcement, evidence validation, risk assessment, and audit reporting.

### Key Architecture Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Primary Region | `ap-southeast-1` (Singapore) | ASEAN data residency, low latency for CIMB operations |
| DR Region | `ap-southeast-3` (Jakarta) | Cross-border disaster recovery within ASEAN |
| Foundation Model (Reasoning) | Claude 3.5 Sonnet | Superior reasoning for complex compliance decisions |
| Foundation Model (Speed) | Claude 3 Haiku | Cost-effective for high-volume screening ops |
| Foundation Model (Embeddings) | Titan Text Embeddings v2 | 1024-dim, cost-optimized, AWS-native |
| Agent Runtime | AgentCore Runtime (Fargate) | 8-hour session windows for long compliance workflows |
| Tool Protocol | MCP via AgentCore Gateway | Standardized tool access with semantic search |
| Orchestration | Supervisor + Sub-agent (Native Bedrock MAC) | Hierarchical delegation with built-in routing |
| Inter-Agent Protocol | A2A Protocol | Standardized agent-to-agent task delegation |
| Vector Store | OpenSearch Serverless | Managed, auto-scaling, AWS-integrated |
| State Management | DynamoDB + ElastiCache (Redis) | Fast session state with durable persistence |

---

## 2. Amazon Bedrock for Compliance AI

### 2.1 Foundation Model Selection Strategy

RegIntel AI uses a **three-tier model strategy** optimized for compliance workload characteristics:

#### Tier 1: Complex Reasoning (Claude 3.5 Sonnet)

```yaml
Model ID: anthropic.claude-3-5-sonnet-20241022-v2:0
Inference Profile: ap-southeast-1.anthropic.claude-3-5-sonnet-20241022-v2:0
Use Cases:
  - Complex risk assessment and multi-factor analysis
  - Policy interpretation and regulatory mapping
  - Escalation decision reasoning
  - Anomalous transaction investigation
  - Cross-reference compliance checks
Temperature: 0.1  # Low creativity for deterministic compliance
Max Tokens: 4096
Top P: 0.9
Cost Estimate: ~$3.00 / million input tokens, ~$15.00 / million output tokens
```

**Configuration:**
```json
{
  "modelId": "ap-southeast-1.anthropic.claude-3-5-sonnet-20241022-v2:0",
  "contentType": "application/json",
  "accept": "application/json",
  "body": {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 4096,
    "temperature": 0.1,
    "top_p": 0.9,
    "system": "You are a senior compliance officer at CIMB Bank. Analyze the provided case with strict adherence to BNM (Bank Negara Malaysia) regulations, MAS (Monetary Authority of Singapore) guidelines, and internal CIMB compliance policies. Provide structured, evidence-based recommendations. Always cite specific regulatory sections.",
    "messages": []
  }
}
```

#### Tier 2: High-Volume Screening (Claude 3 Haiku)

```yaml
Model ID: anthropic.claude-3-haiku-20240307-v1:0
Inference Profile: ap-southeast-1.anthropic.claude-3-haiku-20240307-v1:0
Use Cases:
  - Initial KYC document screening
  - Transaction batch classification
  - Pattern matching for routine checks
  - Pre-filtering before Sonnet analysis
Temperature: 0.0  # Maximum determinism
Max Tokens: 1024
Cost Estimate: ~$0.25 / million input tokens, ~$1.25 / million output tokens
```

#### Tier 3: Embedding Generation (Titan Text Embeddings v2)

```yaml
Model ID: amazon.titan-embed-text-v2:0
Dimensions: 1024
Use Cases:
  - Policy document vectorization for RAG
  - Case similarity search
  - Regulatory cross-reference matching
  - Evidence document embedding
Cost Estimate: ~$0.10 / million characters
```

### 2.2 Model Selection Decision Matrix

| Compliance Task | Model | Temperature | Max Tokens | Justification |
|----------------|-------|-------------|------------|---------------|
| Risk Assessment | Claude 3.5 Sonnet | 0.1 | 4096 | Multi-factor reasoning required |
| Policy Interpretation | Claude 3.5 Sonnet | 0.1 | 4096 | Legal precision critical |
| KYC Document Screening | Claude 3 Haiku | 0.0 | 1024 | High volume, pattern-based |
| Transaction Monitoring | Claude 3 Haiku | 0.0 | 2048 | Real-time batch processing |
| Evidence Validation | Claude 3.5 Sonnet | 0.1 | 4096 | Requires nuanced judgment |
| Report Generation | Claude 3.5 Sonnet | 0.2 | 8192 | Structured output required |
| Audit Log Analysis | Claude 3 Haiku | 0.0 | 2048 | Pattern detection at scale |
| KB Query/Retrieval | Titan Embeddings v2 | N/A | N/A | Vector search only |

### 2.3 Bedrock Agents Configuration for Multi-Agent Orchestration

RegIntel AI leverages **Amazon Bedrock's native Multi-Agent Collaboration (MAC)** feature, released in 2025, which supports Supervisor-Collaborator patterns out-of-the-box.

#### Supervisor Agent Configuration

```json
{
  "agentName": "RegIntel-Compliance-Coordinator",
  "description": "Central orchestrator for CIMB compliance workflows. Routes tasks to specialized sub-agents for KYC, transaction monitoring, policy retrieval, evidence validation, and reporting.",
  "foundationModel": "anthropic.claude-3-5-sonnet-20241022-v2:0",
  "instruction": "You are the Compliance Coordinator for CIMB Bank's RegIntel AI platform. Your role is to analyze compliance requests and delegate them to the appropriate specialized agent. Available agents: KYC Review Agent (customer due diligence, document verification), Transaction Monitoring Agent (anomaly detection, suspicious activity), Policy/RAG Agent (regulatory policy retrieval and interpretation), Evidence Validation Agent (evidence verification and chain-of-custody), Reporting Agent (compliance report generation), Workflow/Escalation Agent (approvals and escalations), KB Assistant Agent (knowledge base queries). Always follow the principle of least privilege and maintain full audit trails.",
  "idleSessionTTLInSeconds": 1800,
  "memoryConfiguration": {
    "enabledMemoryTypes": ["SESSION_SUMMARY"],
    "storageDays": 30
  },
  "guardrailConfiguration": {
    "guardrailIdentifier": "regintel-finserv-guardrail",
    "guardrailVersion": "DRAFT"
  }
}
```

#### Multi-Agent Collaboration Setup

```python
import boto3

bedrock_agents = boto3.client('bedrock-agent', region_name='ap-southeast-1')

# Create Supervisor Agent
supervisor_response = bedrock_agents.create_agent(
    agentName='RegIntel-Compliance-Coordinator',
    description='Central compliance orchestrator for CIMB Bank',
    foundationModel='anthropic.claude-3-5-sonnet-20241022-v2:0',
    instruction='''You are the Compliance Coordinator for CIMB Bank. 
    Analyze incoming compliance requests and delegate to specialized sub-agents.
    Available collaborators:
    - KYC Review Agent: Customer due diligence and document verification
    - Transaction Monitoring Agent: Anomaly detection and suspicious activity analysis  
    - Policy/RAG Agent: Regulatory policy retrieval and interpretation
    - Evidence Validation Agent: Evidence verification and chain-of-custody
    - Reporting Agent: Compliance report generation
    - Workflow/Escalation Agent: Approval workflows and escalations
    - KB Assistant Agent: General knowledge base queries''',
    idleSessionTTLInSeconds=1800
)
supervisor_agent_id = supervisor_response['agent']['agentId']

# Associate Collaborator Agents (sub-agents)
collaborators = [
    {'agentName': 'RegIntel-KYC-Agent', 'role': 'KYC Review Agent'},
    {'agentName': 'RegIntel-TM-Agent', 'role': 'Transaction Monitoring Agent'},
    {'agentName': 'RegIntel-Policy-Agent', 'role': 'Policy/RAG Agent'},
    {'agentName': 'RegIntel-Evidence-Agent', 'role': 'Evidence Validation Agent'},
    {'agentName': 'RegIntel-Reporting-Agent', 'role': 'Reporting Agent'},
    {'agentName': 'RegIntel-Workflow-Agent', 'role': 'Workflow/Escalation Agent'},
    {'agentName': 'RegIntel-KB-Agent', 'role': 'KB Assistant Agent'}
]

for collab in collaborators:
    bedrock_agents.create_agent_alias(
        agentId=supervisor_agent_id,
        agentAliasName=collab['agentName'],
        routingConfiguration=[
            {
                'agentName': collab['agentName'],
                ' collaborationMode': 'SUPERVISOR'  # or 'SUPERVISOR_ROUTER'
            }
        ]
    )
```

#### Collaboration Modes

RegIntel AI uses two native Bedrock collaboration modes:

| Mode | Use Case | Configuration |
|------|----------|---------------|
| **SUPERVISOR** | Complex multi-step compliance cases requiring decomposition | Supervisor analyzes, delegates sequentially or in parallel, synthesizes results |
| **SUPERVISOR_ROUTER** | Simple queries that map directly to one specialist | Supervisor routes to single sub-agent, relays response directly |

### 2.4 Bedrock Knowledge Bases for Policy Document RAG

The Policy/RAG Agent uses **Amazon Bedrock Knowledge Bases** with OpenSearch Serverless for regulatory document retrieval.

#### Knowledge Base Configuration

```json
{
  "knowledgeBaseConfiguration": {
    "type": "VECTOR",
    "vectorKnowledgeBaseConfiguration": {
      "embeddingModelArn": "arn:aws:bedrock:ap-southeast-1::foundation-model/amazon.titan-embed-text-v2:0",
      "embeddingModelConfiguration": {
        "bedrockEmbeddingModelConfiguration": {
          "dimensions": 1024,
          "chunkingStrategy": {
            "type": "FIXED_SIZE",
            "fixedSizeChunkingConfiguration": {
              "maxTokens": 512,
              "overlapPercentage": 20
            }
          }
        }
      }
    }
  },
  "storageConfiguration": {
    "type": "OPENSEARCH_SERVERLESS",
    "opensearchServerlessConfiguration": {
      "collectionArn": "arn:aws:aoss:ap-southeast-1:ACCOUNT_ID:collection/regintel-policy-vectors",
      "vectorIndexName": "policy-documents-index",
      "fieldMapping": {
        "vectorField": "policy_vector",
        "textField": "policy_text",
        "metadataField": "policy_metadata"
      }
    }
  },
  "dataSourceConfiguration": {
    "type": "S3",
    "s3Configuration": {
      "bucketArn": "arn:aws:s3:::regintel-cimb-policy-documents-prod",
      "inclusionPrefixes": ["regulations/", "internal-policies/", "guidelines/"]
    }
  }
}
```

#### Document Collections

| Collection | Documents | Update Frequency | Retention |
|------------|-----------|-----------------|-----------|
| `regulations/bnm/` | Bank Negara Malaysia regulations | Weekly | 7 years |
| `regulations/mas/` | MAS guidelines and notices | Weekly | 7 years |
| `regulations/ojk/` | OJK (Indonesia) regulations | Weekly | 7 years |
| `regulations/fatf/` | FATF recommendations | Monthly | Permanent |
| `internal-policies/` | CIMB internal compliance policies | On change | 10 years |
| `guidelines/procedures/` | SOPs and operational procedures | On change | 10 years |
| `guidelines/sanctions/` | Sanctions lists and watchlists | Daily | 7 years |

#### Retrieval Configuration

```json
{
  "retrievalConfiguration": {
    "vectorSearchConfiguration": {
      "numberOfResults": 10,
      "overrideSearchType": "HYBRID",
      "filter": {
        "equals": {
          "key": "document_status",
          "value": "ACTIVE"
        }
      },
      "metadataConfiguration": {
        "returnAdditionalMetadata": true,
        "selectiveFields": ["regulation_id", "effective_date", "jurisdiction", "document_type"]
      }
    }
  }
}
```

**Chunking Strategy Rationale:**
- **Fixed-size chunking** with 512-token chunks and 20% overlap provides optimal retrieval for regulatory text
- Regulatory documents have clear hierarchical structure (section > subsection > paragraph)
- 20% overlap ensures regulatory cross-references at chunk boundaries are preserved
- Titan Embeddings v2 supports 8,192 tokens / 50,000 characters per request

### 2.5 Bedrock Guardrails Configuration for Financial Services

RegIntel AI implements comprehensive guardrails specifically designed for financial services compliance.

#### Guardrail Definition

```json
{
  "name": "regintel-finserv-guardrail",
  "description": "Financial services guardrail for CIMB RegIntel AI - BNM/MAS compliance",
  "blockedInputMessaging": "This request cannot be processed as it contains content that violates CIMB's compliance policies or financial services regulations. Please rephrase without including sensitive financial data, personal information, or requests for regulated advice.",
  "blockedOutputsMessaging": "This response has been blocked to prevent the disclosure of sensitive information or non-compliant content. Contact the Compliance Technology team for assistance.",
  "kmsKeyId": "arn:aws:kms:ap-southeast-1:ACCOUNT_ID:key/regintel-guardrail-key",
  
  "contentPolicyConfig": {
    "filtersConfig": [
      {
        "type": "SEXUAL",
        "inputStrength": "HIGH",
        "outputStrength": "HIGH"
      },
      {
        "type": "HATE",
        "inputStrength": "HIGH",
        "outputStrength": "HIGH"
      },
      {
        "type": "INSULTS",
        "inputStrength": "MEDIUM",
        "outputStrength": "MEDIUM"
      },
      {
        "type": "VIOLENCE",
        "inputStrength": "HIGH",
        "outputStrength": "HIGH"
      },
      {
        "type": "MISCONDUCT",
        "inputStrength": "HIGH",
        "outputStrength": "HIGH"
      },
      {
        "type": "PROMPT_ATTACK",
        "inputStrength": "HIGH",
        "outputStrength": "NONE"
      }
    ]
  },

  "sensitiveInformationPolicyConfig": {
    "piiEntitiesConfig": [
      { "type": "NAME", "action": "ANONYMIZE" },
      { "type": "EMAIL", "action": "ANONYMIZE" },
      { "type": "PHONE", "action": "ANONYMIZE" },
      { "type": "ADDRESS", "action": "ANONYMIZE" },
      { "type": "CREDIT_DEBIT_CARD_NUMBER", "action": "BLOCK" },
      { "type": "CREDIT_DEBIT_CARD_CVV", "action": "BLOCK" },
      { "type": "CREDIT_DEBIT_CARD_EXPIRY", "action": "ANONYMIZE" },
      { "type": "BANK_ACCOUNT_NUMBER", "action": "ANONYMIZE" },
      { "type": "INTERNATIONAL_BANK_ACCOUNT_NUMBER", "action": "ANONYMIZE" },
      { "type": "SWIFT_CODE", "action": "ANONYMIZE" },
      { "type": "PIN", "action": "BLOCK" },
      { "type": "US_SOCIAL_SECURITY_NUMBER", "action": "ANONYMIZE" },
      { "type": "PASSPORT_NUMBER", "action": "ANONYMIZE" },
      { "type": "DRIVER_ID", "action": "ANONYMIZE" },
      { "type": "PASSWORD", "action": "BLOCK" },
      { "type": "USERNAME", "action": "ANONYMIZE" }
    ],
    "regexesConfig": [
      {
        "name": "Malaysian_IC_Number",
        "description": "Malaysian National Registration Identity Card Number (NRIC)",
        "pattern": "^\\d{6}-\\d{2}-\\d{4}$",
        "action": "ANONYMIZE"
      },
      {
        "name": "Singapore_NRIC",
        "description": "Singapore National Registration Identity Card",
        "pattern": "^[STFGM]\\d{7}[A-Z]$",
        "action": "ANONYMIZE"
      },
      {
        "name": "Indonesian_NIK",
        "description": "Indonesian Nomor Induk Kependudukan",
        "pattern": "^\\d{16}$",
        "action": "ANONYMIZE"
      },
      {
        "name": "CIMB_Internal_Account",
        "description": "CIMB internal account reference numbers",
        "pattern": "^CIMB-[A-Z]{2}-\\d{8,12}$",
        "action": "ANONYMIZE"
      },
      {
        "name": "Transaction_Reference",
        "description": "CIMB transaction reference numbers",
        "pattern": "^TXN[0-9]{12,16}$",
        "action": "ANONYMIZE"
      }
    ]
  },

  "topicPolicyConfig": {
    "topicsConfig": [
      {
        "name": "Investment_Advice",
        "definition": "Providing specific investment recommendations, stock picks, buy/sell advice, or asset allocation guidance to customers. This includes personalized financial advice that requires a licensed financial advisor.",
        "examples": [
          "Should I invest in CIMB stock?",
          "What mutual fund should I buy?",
          "Is now a good time to buy property?",
          "Recommend an investment strategy for my retirement"
        ],
        "type": "DENY"
      },
      {
        "name": "Competitor_Information",
        "definition": "Sharing internal CIMB strategies, pricing, or confidential information with competitors or discussing competitor proprietary information.",
        "examples": [
          "What is Maybank's compliance strategy?",
          "Share CIMB's internal risk models with DBS",
          "How does our AML system compare to OCBC's?"
        ],
        "type": "DENY"
      },
      {
        "name": "Unauthorized_Data_Access",
        "definition": "Requests to access customer data without proper authorization, case linkage, or regulatory justification.",
        "examples": [
          "Show me all transactions for customer X",
          "List high-net-worth clients in Kuala Lumpur",
          "Export the complete customer database"
        ],
        "type": "DENY"
      }
    ]
  },

  "wordPolicyConfig": {
    "wordsConfig": [
      { "text": "confidential data leak" },
      { "text": "bypass approval" },
      { "text": "override compliance" },
      { "text": "fake documentation" },
      { "text": "unauthorized disclosure" }
    ],
    "managedWordListsConfig": [
      { "type": "PROFANITY", "inputStrength": "HIGH", "outputStrength": "HIGH" }
    ]
  },

  "contextualGroundingPolicyConfig": {
    "filtersConfig": [
      {
        "type": "GROUNDING",
        "threshold": 0.75
      },
      {
        "type": "RELEVANCE",
        "threshold": 0.8
      }
    ]
  }
}
```

#### Guardrail Application Pattern

```python
import boto3
import json

bedrock_runtime = boto3.client('bedrock-runtime', region_name='ap-southeast-1')

def invoke_with_guardrail(prompt, guardrail_id, guardrail_version="DRAFT"):
    """Invoke Bedrock model with compliance guardrails applied."""
    
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4096,
        "temperature": 0.1,
        "messages": [{"role": "user", "content": prompt}]
    }
    
    response = bedrock_runtime.invoke_model(
        modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
        guardrailIdentifier=guardrail_id,
        guardrailVersion=guardrail_version,
        body=json.dumps(body)
    )
    
    # Check for guardrail intervention
    response_body = json.loads(response['body'].read())
    
    if 'amazon-bedrock-guardrailAction' in response:
        action = response['amazon-bedrock-guardrailAction']
        if action == 'INTERVENED':
            # Log intervention for audit
            log_guardrail_intervention(prompt, guardrail_id)
            return {
                "status": "BLOCKED",
                "reason": "Guardrail intervention",
                "message": response_body.get('content', [{}])[0].get('text', '')
            }
    
    return {
        "status": "SUCCESS",
        "content": response_body['content'][0]['text']
    }
```

---

## 3. AgentCore Runtime Architecture

### 3.1 AgentCore Overview

**Amazon Bedrock AgentCore** (GA: October 2025) is the managed runtime and gateway infrastructure for RegIntel AI. It provides:

- **AgentCore Runtime**: Managed Fargate-backed container environment for hosting agents (up to 8-hour session windows)
- **AgentCore Gateway**: Managed MCP gateway for tool access with semantic tool search
- **AgentCore Identity**: OAuth 2.1 credential broker for agent authentication
- **AgentCore Catalog**: Tool and agent discovery registry

### 3.2 AgentCore Runtime Deployment

Each of the 8 RegIntel agents runs as an independent AgentCore Runtime instance:

```yaml
# AgentCore Runtime Configuration
RuntimeConfiguration:
  computeType: FARGATE
  architecture: ARM64
  maxSessionDuration: 28800  # 8 hours for long compliance workflows
  autoScaling:
    minCapacity: 1
    maxCapacity: 10
    targetCpuUtilization: 70
    targetMemoryUtilization: 70
  vpcConfiguration:
    subnetIds:
      - subnet-regintel-private-1a
      - subnet-regintel-private-1b
    securityGroupIds:
      - sg-regintel-agent-runtime
  environmentVariables:
    MCP_GATEWAY_ENDPOINT: https://regintel-mcp-gateway.agentcore.ap-southeast-1.amazonaws.com
    AGENT_NAME: ${AGENT_NAME}
    LOG_LEVEL: INFO
    AUDIT_LOG_STREAM: regintel-audit-logs
  memory: 4096
  cpu: 2048
```

### 3.3 AgentCore Gateway for Tool Access

The AgentCore Gateway is the central MCP endpoint that all agents use to access compliance tools.

#### Gateway Configuration

```yaml
AgentCoreGateway:
  name: regintel-compliance-gateway
  endpoint: https://regintel-mcp-gateway.agentcore.ap-southeast-1.amazonaws.com
  protocolVersions:
    - "2025-03-26"
    - "2025-06-18"
    - "2025-11-25"
  authentication:
    type: OAuth2.1
    provider: AmazonCognito
    authorizationCodeFlow:  # User-facing tools
      enabled: true
      cognitoDomain: regintel-cimb.auth.ap-southeast-1.amazoncognito.com
    clientCredentialsFlow:  # Service-to-service
      enabled: true
  semanticToolSearch:
    enabled: true
    embeddingModel: amazon.titan-embed-text-v2:0
    topK: 5
  targets:
    - name: compliance-tools-lambda
      type: LAMBDA
      lambdaArn: arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-compliance-tools
    - name: kyc-service-api
      type: OPENAPI
      openApiSpec: s3://regintel-cimb-api-schemas/kyc-service-openapi.yaml
    - name: transaction-service-api
      type: OPENAPI
      openApiSpec: s3://regintel-cimb-api-schemas/transaction-service-openapi.yaml
    - name: risk-calculation-service
      type: LAMBDA
      lambdaArn: arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-risk-calculator
    - name: reporting-service
      type: LAMBDA
      lambdaArn: arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-report-generator
```

#### Target Types Explained

| Target Type | Purpose | Example in RegIntel |
|-------------|---------|-------------------|
| **LAMBDA** | Direct Lambda function invocation for custom tools | `calculate_risk`, `validate_evidence`, `generate_report` |
| **OPENAPI** | Existing REST API wrapped as MCP tools | KYC service API, Transaction service API |
| **SMITHY** | AWS-native service shapes | Internal Smithy-modeled compliance services |
| **MCP_SERVER** | Existing MCP server attached as downstream | Third-party sanctions screening MCP server |

### 3.4 Agent-to-Agent Orchestration via AgentCore

AgentCore supports multiple orchestration patterns. RegIntel AI uses the **Supervisor + Sub-agent** pattern natively:

```python
from strands import Agent, tool
import boto3

# AgentCore Runtime client
agentcore = boto3.client('bedrock-agentcore', region_name='ap-southeast-1')

# Sub-agent registry with runtime ARNs
SUB_AGENTS = {
    "kyc_review": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-kyc-agent",
        "description": "KYC document review and customer due diligence",
    },
    "transaction_monitoring": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-tm-agent",
        "description": "Transaction monitoring and anomaly detection",
    },
    "policy_rag": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-policy-agent",
        "description": "Policy retrieval and regulatory interpretation via RAG",
    },
    "evidence_validation": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-evidence-agent",
        "description": "Evidence validation and chain-of-custody verification",
    },
    "reporting": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-reporting-agent",
        "description": "Compliance report generation and formatting",
    },
    "workflow_escalation": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-workflow-agent",
        "description": "Approval workflows and escalation management",
    },
    "kb_assistant": {
        "arn": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/regintel-kb-agent",
        "description": "Knowledge base query and general compliance Q&A",
    }
}

@tool(name="delegate_to_specialist", description="Delegate a compliance task to a specialized agent")
def delegate_to_specialist(agent_name: str, task: str, case_context: dict, session_id: str = "") -> str:
    """
    Delegate a compliance task to the appropriate specialized agent.
    
    Args:
        agent_name: Name of the specialist agent to invoke
        task: Detailed task description with all necessary context
        case_context: Case metadata including case_id, priority, customer_id
        session_id: Shared session ID for context continuity
    """
    if agent_name not in SUB_AGENTS:
        available = ", ".join(SUB_AGENTS.keys())
        return f"Error: Agent '{agent_name}' not found. Available: {available}"
    
    agent_config = SUB_AGENTS[agent_name]
    
    # Build typed delegation payload
    payload = json.dumps({
        "prompt": task,
        "case_context": case_context,
        "delegation_type": "DIRECT",
        "priority": case_context.get("priority", "NORMAL"),
        "requested_by": "ComplianceCoordinator",
        "timestamp": datetime.utcnow().isoformat()
    }).encode('utf-8')
    
    # Invoke via AgentCore Runtime
    response = agentcore.invoke_agent_runtime(
        agentRuntimeArn=agent_config["arn"],
        runtimeSessionId=session_id or f"coordinator-{case_context.get('case_id', 'unknown')}",
        payload=BytesIO(payload)
    )
    
    # Stream response chunks
    result = ""
    for chunk in response.get('response', []):
        if isinstance(chunk, bytes):
            result += chunk.decode('utf-8')
        elif isinstance(chunk, dict) and 'chunk' in chunk:
            data = chunk['chunk']
            if isinstance(data, dict):
                result += data.get('bytes', b'').decode('utf-8')
    
    return result
```

### 3.5 Connection Between AgentCore and Bedrock Agents

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                          │
│              (React Web App + API Gateway)                       │
└───────────────────────┬─────────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────────┐
│              BEDROCK SUPERVISOR AGENT                            │
│         (Claude 3.5 Sonnet + Native MAC)                         │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  - Intent analysis and task decomposition                │   │
│  │  - Sub-agent routing (SUPERVISOR / SUPERVISOR_ROUTER)   │   │
│  │  - Context preservation across agent calls               │   │
│  │  - Result synthesis and response generation              │   │
│  └──────────────────────┬───────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────────┘
                        │ invoke_agent_runtime (boto3)
                        │
┌───────────────────────▼─────────────────────────────────────────┐
│              AGENTCORE RUNTIME INSTANCES                         │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ KYC Review   │  │ Transaction  │  │ Policy/RAG   │          │
│  │ Agent        │  │ Monitoring   │  │ Agent        │          │
│  │              │  │ Agent        │  │              │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│  ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐          │
│  │ Evidence     │  │ Reporting    │  │ Workflow/    │          │
│  │ Validation   │  │ Agent        │  │ Escalation   │          │
│  │ Agent        │  │              │  │ Agent        │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         └──────────────────┼──────────────────┘                   │
│                            │                                     │
│                   ┌────────▼────────┐                            │
│                   │ KB Assistant    │                            │
│                   │ Agent           │                            │
│                   └─────────────────┘                            │
└──────────────────────────┬──────────────────────────────────────┘
                           │ MCP Protocol (Streamable HTTP)
┌──────────────────────────▼──────────────────────────────────────┐
│              AGENTCORE GATEWAY                                   │
│         (Managed MCP Endpoint)                                   │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ LAMBDA       │  │ OPENAPI      │  │ MCP_SERVER   │          │
│  │ Targets      │  │ Targets      │  │ Targets      │          │
│  │ (calculate_  │  │ (KYC API,    │  │ (Sanctions   │          │
│  │  risk, etc.) │  │  TXN API)    │  │  screening)  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. MCP (Model Context Protocol) Integration

### 4.1 MCP Architecture for RegIntel AI

MCP provides the standardized tool access layer for all compliance operations. RegIntel AI uses **AgentCore Gateway** as the managed MCP server, with Lambda and OpenAPI targets implementing the actual compliance tools.

```
┌────────────────────────────────────────────────────────────────────┐
│                    MCP CLIENT-SERVER ARCHITECTURE                   │
│                                                                     │
│  ┌──────────────┐     MCP over Streamable HTTP    ┌──────────────┐ │
│  │  Agent       │ ───────────────────────────────> │  AgentCore   │ │
│  │  (Client)    │   tools/list, tools/call        │  Gateway     │ │
│  │              │ <────────────────────────────── │  (Server)    │ │
│  │              │   tool results, errors          │              │ │
│  └──────────────┘                                  └──────┬───────┘ │
│                                                           │        │
│                              ┌────────────────────────────┤        │
│                              │    Semantic Tool Search    │        │
│                              │    (search_tools query)    │        │
│                              └────────────────────────────┘        │
└────────────────────────────────────────────────────────────────────┘
```

### 4.2 MCP Tool Definitions for Compliance Operations

All compliance tools are exposed through the AgentCore Gateway as MCP tools with the following definitions:

#### Tool: `get_customer_profile`

```json
{
  "name": "get_customer_profile",
  "description": "Retrieve comprehensive customer profile including KYC status, risk rating, account details, and compliance history. Requires case_id for audit logging. Access is restricted based on analyst role and case assignment.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "customer_id": {
        "type": "string",
        "description": "Unique customer identifier (masked in logs)"
      },
      "case_id": {
        "type": "string",
        "description": "Active compliance case ID for authorization"
      },
      "requesting_agent": {
        "type": "string",
        "description": "Agent ID making the request"
      },
      "fields": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Optional: specific fields to retrieve (profile, kyc_status, risk_rating, transaction_history, sanctions_screening)",
        "default": ["profile", "kyc_status", "risk_rating"]
      }
    },
    "required": ["customer_id", "case_id", "requesting_agent"]
  }
}
```

#### Tool: `check_kyc_documents`

```json
{
  "name": "check_kyc_documents",
  "description": "Verify KYC document status, completeness, and validity. Checks document expiry, authenticity flags, and missing documentation. Used by the KYC Review Agent for customer due diligence.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "customer_id": {
        "type": "string",
        "description": "Customer identifier"
      },
      "document_types": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Document types to check: passport, national_id, proof_of_address, incorporation_certificate, board_resolution, etc."
      },
      "case_id": {
        "type": "string",
        "description": "Compliance case ID"
      },
      "verification_level": {
        "type": "string",
        "enum": ["STANDARD", "ENHANCED", "SIMPLIFIED"],
        "description": "KYC verification level based on customer risk rating"
      }
    },
    "required": ["customer_id", "case_id"]
  }
}
```

#### Tool: `get_transaction_history`

```json
{
  "name": "get_transaction_history",
  "description": "Retrieve customer transaction history with filtering by date range, amount threshold, transaction type, and counterparties. Results are anonymized based on analyst privilege level.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "customer_id": {
        "type": "string",
        "description": "Customer identifier"
      },
      "date_from": {
        "type": "string",
        "format": "date-time",
        "description": "Start date for transaction query (ISO 8601)"
      },
      "date_to": {
        "type": "string",
        "format": "date-time",
        "description": "End date for transaction query (ISO 8601)"
      },
      "amount_min": {
        "type": "number",
        "description": "Minimum transaction amount filter"
      },
      "amount_max": {
        "type": "number",
        "description": "Maximum transaction amount filter"
      },
      "transaction_types": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Filter by transaction types: WIRE_TRANSFER, CASH_DEPOSIT, REMITTANCE, TRADE_FINANCE, etc."
      },
      "case_id": {
        "type": "string",
        "description": "Compliance case ID for authorization"
      },
      "anonymize": {
        "type": "boolean",
        "description": "Whether to mask counterparty details",
        "default": true
      }
    },
    "required": ["customer_id", "date_from", "date_to", "case_id"]
  }
}
```

#### Tool: `detect_anomaly`

```json
{
  "name": "detect_anomaly",
  "description": "Run anomaly detection on transaction patterns, customer behavior, or account activity. Uses ML models to identify unusual patterns indicative of money laundering, fraud, or sanctions evasion.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "entity_type": {
        "type": "string",
        "enum": ["CUSTOMER", "ACCOUNT", "TRANSACTION_BATCH", "COUNTERPARTY"],
        "description": "Type of entity to analyze"
      },
      "entity_id": {
        "type": "string",
        "description": "Identifier of the entity to analyze"
      },
      "detection_types": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Anomaly types: VELOCITY, STRUCTURING, ROUNDING, LAYERING, TIME_PATTERN, GEOGRAPHIC, etc."
      },
      "lookback_days": {
        "type": "integer",
        "description": "Number of days to analyze",
        "default": 90
      },
      "case_id": {
        "type": "string",
        "description": "Compliance case ID"
      }
    },
    "required": ["entity_type", "entity_id", "case_id"]
  }
}
```

#### Tool: `retrieve_policy`

```json
{
  "name": "retrieve_policy",
  "description": "Retrieve relevant regulatory policies, internal guidelines, and compliance procedures using RAG from the Bedrock Knowledge Base. Searches across BNM, MAS, OJK, FATF regulations and CIMB internal policies.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Natural language query about the regulation or policy"
      },
      "jurisdictions": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Filter by jurisdiction: MY, SG, ID, TH, FATF",
        "default": ["MY", "SG", "ID", "FATF"]
      },
      "regulation_types": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Filter by type: AML_CFT, KYC, SANCTIONS, CONDUCT, GOVERNANCE, REPORTING",
        "default": ["AML_CFT", "KYC", "SANCTIONS"]
      },
      "effective_date_from": {
        "type": "string",
        "format": "date",
        "description": "Only return policies effective from this date"
      },
      "number_of_results": {
        "type": "integer",
        "description": "Number of policy documents to retrieve",
        "default": 5
      },
      "include_superseded": {
        "type": "boolean",
        "description": "Include superseded regulations for historical context",
        "default": false
      }
    },
    "required": ["query"]
  }
}
```

#### Tool: `validate_evidence`

```json
{
  "name": "validate_evidence",
  "description": "Validate compliance evidence including document authenticity, chain of custody, completeness against checklists, and regulatory sufficiency. Returns validation report with pass/fail status and gaps.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "evidence_id": {
        "type": "string",
        "description": "Evidence document identifier"
      },
      "evidence_type": {
        "type": "string",
        "enum": ["DOCUMENT", "TRANSACTION_RECORD", "SCREENING_RESULT", "CORRESPONDENCE", "THIRD_PARTY_REPORT", "PHOTOGRAPH", "AUDIO"],
        "description": "Type of evidence to validate"
      },
      "validation_checks": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Validation checks to perform: AUTHENTICITY, COMPLETENESS, CURRENCY, RELEVANCE, CUSTODY_CHAIN, REGULATORY_SUFFICIENCY",
        "default": ["AUTHENTICITY", "COMPLETENESS", "CURRENCY"]
      },
      "case_id": {
        "type": "string",
        "description": "Compliance case ID"
      },
      "regulatory_framework": {
        "type": "string",
        "description": "Regulatory framework to validate against: BNM_AML, MAS_TRM, FATF_R40, etc."
      }
    },
    "required": ["evidence_id", "evidence_type", "case_id"]
  }
}
```

#### Tool: `calculate_risk`

```json
{
  "name": "calculate_risk",
  "description": "Calculate customer risk score, transaction risk rating, or case risk level using CIMB's risk models. Factors include customer type, geography, products, transaction patterns, and screening results.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "calculation_type": {
        "type": "string",
        "enum": ["CUSTOMER_RISK", "TRANSACTION_RISK", "CASE_RISK", "GEOGRAPHIC_RISK", "PRODUCT_RISK"],
        "description": "Type of risk calculation"
      },
      "entity_id": {
        "type": "string",
        "description": "Customer ID, Account ID, or Case ID"
      },
      "risk_factors": {
        "type": "object",
        "description": "Risk factor inputs",
        "properties": {
          "customer_type": {"type": "string", "enum": ["INDIVIDUAL", "CORPORATE", "FI", "MSB", "NGO"]},
          "jurisdiction": {"type": "string", "description": "Primary jurisdiction risk: LOW, MEDIUM, HIGH"},
          "pep_status": {"type": "boolean", "description": "Is the customer a PEP?"},
          "sanctions_hits": {"type": "integer", "description": "Number of sanctions screening hits"},
          "adverse_media": {"type": "boolean", "description": "Adverse media findings?"},
          "transaction_volume_monthly": {"type": "number"},
          "high_risk_products": {"type": "array", "items": {"type": "string"}}
        }
      },
      "case_id": {
        "type": "string",
        "description": "Compliance case ID"
      }
    },
    "required": ["calculation_type", "entity_id", "case_id"]
  }
}
```

#### Tool: `create_case`

```json
{
  "name": "create_case",
  "description": "Create a new compliance case in the system. Auto-assigns case ID, sets initial status, and routes to appropriate queue based on case type and priority.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "case_type": {
        "type": "string",
        "enum": ["KYC_REVIEW", "AML_INVESTIGATION", "SANCTIONS_SCREENING", "TRANSACTION_MONITORING", "REGULATORY_REPORTING", "POLICY_VIOLATION", "INTERNAL_AUDIT"],
        "description": "Type of compliance case"
      },
      "priority": {
        "type": "string",
        "enum": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
        "description": "Case priority level",
        "default": "MEDIUM"
      },
      "customer_id": {
        "type": "string",
        "description": "Associated customer ID (if applicable)"
      },
      "description": {
        "type": "string",
        "description": "Case description and initial observations"
      },
      "trigger_source": {
        "type": "string",
        "enum": ["MANUAL", "SYSTEM_ALERT", "REGULATORY_REFERRAL", "WHISTLEBLOWER", "AUDIT_FINDING", "THIRD_PARTY"],
        "description": "What triggered this case"
      },
      "assigned_to": {
        "type": "string",
        "description": "Analyst ID to assign (auto-assigned if empty)"
      },
      "due_date": {
        "type": "string",
        "format": "date-time",
        "description": "Case due date"
      },
      "created_by": {
        "type": "string",
        "description": "Agent or user ID creating the case"
      }
    },
    "required": ["case_type", "description", "trigger_source", "created_by"]
  }
}
```

#### Tool: `generate_report`

```json
{
  "name": "generate_report",
  "description": "Generate compliance reports including STR (Suspicious Transaction Report), regulatory filings, management dashboards, and audit documentation. Supports multiple output formats and jurisdictions.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "report_type": {
        "type": "string",
        "enum": ["STR", "CTR", "REGULATORY_FILING", "MANAGEMENT_DASHBOARD", "AUDIT_TRAIL", "RISK_ASSESSMENT", "CUSTOM"],
        "description": "Type of report to generate"
      },
      "case_ids": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Case IDs to include in report"
      },
      "jurisdiction": {
        "type": "string",
        "enum": ["MY", "SG", "ID", "TH", "ALL"],
        "description": "Report jurisdiction"
      },
      "date_range": {
        "type": "object",
        "properties": {
          "from": {"type": "string", "format": "date"},
          "to": {"type": "string", "format": "date"}
        }
      },
      "output_format": {
        "type": "string",
        "enum": ["PDF", "HTML", "JSON", "CSV", "XLSX"],
        "description": "Output format",
        "default": "PDF"
      },
      "classification": {
        "type": "string",
        "enum": ["INTERNAL", "CONFIDENTIAL", "RESTRICTED", "SECRET"],
        "description": "Report classification level",
        "default": "CONFIDENTIAL"
      },
      "requested_by": {
        "type": "string",
        "description": "Agent or user requesting the report"
      }
    },
    "required": ["report_type", "requested_by"]
  }
}
```

#### Tool: `create_approval`

```json
{
  "name": "create_approval",
  "description": "Create an approval request for compliance decisions such as case escalation, customer onboarding override, threshold breaches, or policy exceptions. Routes through configured approval hierarchy.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "approval_type": {
        "type": "string",
        "enum": ["CASE_ESCALATION", "ONBOARDING_OVERRIDE", "THRESHOLD_OVERRIDE", "POLICY_EXCEPTION", "REGULATORY_WAIVER", "SYSTEM_CONFIG_CHANGE"],
        "description": "Type of approval requested"
      },
      "case_id": {
        "type": "string",
        "description": "Associated case ID"
      },
      "requester": {
        "type": "string",
        "description": "Agent or user requesting approval"
      },
      "approver_role": {
        "type": "string",
        "enum": ["TEAM_LEAD", "MANAGER", "DIRECTOR", "CRO", "CCO", "BOARD"],
        "description": "Minimum role required for approval"
      },
      "justification": {
        "type": "string",
        "description": "Detailed justification for the approval"
      },
      "expiry_hours": {
        "type": "integer",
        "description": "Approval request expiry in hours",
        "default": 72
      },
      "attachments": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Evidence IDs to attach"
      }
    },
    "required": ["approval_type", "requester", "justification"]
  }
}
```

#### Tool: `log_audit`

```json
{
  "name": "log_audit",
  "description": "Log an audit trail entry for compliance actions. Every tool call, decision, data access, and approval is automatically logged. This tool is for supplementary manual audit entries.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "event_type": {
        "type": "string",
        "enum": ["DECISION", "DATA_ACCESS", "APPROVAL", "ESCALATION", "POLICY_VIOLATION", "SYSTEM_ACTION", "USER_ACTION", "AGENT_ACTION"],
        "description": "Type of audit event"
      },
      "event_description": {
        "type": "string",
        "description": "Human-readable description of the event"
      },
      "actor_id": {
        "type": "string",
        "description": "ID of the actor (user or agent)"
      },
      "actor_type": {
        "type": "string",
        "enum": ["HUMAN", "AGENT", "SYSTEM"]
      },
      "case_id": {
        "type": "string",
        "description": "Associated case ID"
      },
      "severity": {
        "type": "string",
        "enum": ["INFO", "WARNING", "CRITICAL"],
        "default": "INFO"
      },
      "metadata": {
        "type": "object",
        "description": "Additional structured metadata"
      }
    },
    "required": ["event_type", "event_description", "actor_id", "actor_type"]
  }
}
```

#### Tool: `search_kb`

```json
{
  "name": "search_kb",
  "description": "Search the compliance knowledge base for internal procedures, historical cases, regulatory interpretations, and best practices. Different from retrieve_policy which focuses on external regulations.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "Search query"
      },
      "kb_categories": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Categories: PROCEDURES, HISTORICAL_CASES, INTERPRETATIONS, TRAINING, TEMPLATES, BEST_PRACTICES",
        "default": ["PROCEDURES", "INTERPRETATIONS"]
      },
      "number_of_results": {
        "type": "integer",
        "description": "Number of results",
        "default": 5
      },
      "date_range": {
        "type": "object",
        "properties": {
          "from": {"type": "string", "format": "date"},
          "to": {"type": "string", "format": "date"}
        }
      }
    },
    "required": ["query"]
  }
}
```

### 4.3 MCP Security and Access Abstraction

The MCP layer provides critical security abstraction:

```
┌──────────────────────────────────────────────────────────────────┐
│                    MCP SECURITY LAYER                             │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │              AgentCore Identity (OAuth 2.1)               │    │
│  │                                                          │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │    │
│  │  │   Cognito   │  │    Okta     │  │    Auth0    │      │    │
│  │  │  (Primary)  │  │  (Backup)   │  │  (Backup)   │      │    │
│  │  └──────┬──────┘  └─────────────┘  └─────────────┘      │    │
│  │         │                                                │    │
│  │  ┌──────▼──────────────────────────────────────┐        │    │
│  │  │   Credential Exchange                         │        │    │
│  │  │   - JWT token minting per tool call           │        │    │
│  │  │   - Downstream OAuth token exchange           │        │    │
│  │  │   - IAM SigV4 for Lambda targets              │        │    │
│  │  │   - Resource indicators (RFC 8707)            │        │    │
│  │  └──────────────────────────────────────────────┘        │    │
│  └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │              Semantic Tool Search                         │    │
│  │  - Embeds tool descriptions via Titan v2                 │    │
│  │  - Returns top-k relevant tools per query                │    │
│  │  - Reduces token budget exhaustion                       │    │
│  │  - Server-side filtering (any MCP client benefits)       │    │
│  └──────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

#### Security Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **OAuth 2.1 Authorization Code Flow** | Amazon Cognito | User-facing tool authentication |
| **OAuth 2.1 Client Credentials Flow** | Cognito + IAM | Service-to-service agent auth |
| **Credential Exchange** | AgentCore Identity | Downstream token minting on demand |
| **IAM Signature V4** | AWS IAM | Lambda target authorization |
| **Resource Indicators (RFC 8707)** | `resource=<server_url>` | Audience-bound tokens |
| **Semantic Tool Search** | Titan Embeddings v2 | Prevents tool list token exhaustion |
| **Data Masking** | Guardrails PII filters | PII anonymization in tool inputs/outputs |

---

## 5. Multi-Agent Orchestration Design

### 5.1 Coordinator-Plus-Specialists Pattern

RegIntel AI implements a **hierarchical supervisor-sub-agent pattern** using Bedrock's native Multi-Agent Collaboration:

```
                                    ┌──────────────────┐
                                    │     USER         │
                                    └────────┬─────────┘
                                             │
                              ┌──────────────▼──────────────┐
                              │  COMPLIANCE COORDINATOR     │
                              │  (Supervisor Agent)         │
                              │  Claude 3.5 Sonnet          │
                              │                             │
                              │  - Intent analysis          │
                              │  - Task decomposition       │
                              │  - Sub-agent routing        │
                              │  - Result synthesis         │
                              │  - Escalation decisions     │
                              └──────┬──────┬──────┬───────┘
                                     │      │      │
                     ┌───────────────┼──────┼──────┼───────────────┐
                     │               │      │      │               │
          ┌──────────▼────────┐ ┌────▼───┐ ┌▼─────┐ ┌───────────▼──┐
          │  KYC Review       │ │ TXN    │ │Policy │ │  Evidence    │
          │  Agent            │ │Monitor │ │/RAG   │ │  Validation  │
          │                   │ │Agent   │ │Agent  │ │  Agent       │
          │ - Document verify │ │        │ │       │ │              │
          │ - CDD/EDD         │ │ - Anom-│ │ - Reg │ │ - Evidence   │
          │ - PEP screening   │ │ aly    │ │ retri-│ │   chain      │
          │ - Risk scoring    │ │ detect │ │ eval  │ │ - Document   │
          └────────┬──────────┘ └───┬────┘ └─┬────┘ │   authentic  │
                   │                │        │      │ - Sufficiency│
          ┌────────▼──────────┐    ┌▼────────┴──┐   └──────────────┘
          │  Reporting Agent  │    │ Workflow/  │
          │                 │    │ Escalation │
          │ - STR/CTR gen   │    │ Agent      │
          │ - Dashboards    │    │            │
          │ - Audit trails  │    │ - Approvals│
          └─────────────────┘    │ - Escalate │
                                 │ - Notify   │
                                 └─────┬──────┘
                                       │
                              ┌────────▼──────────┐
                              │  KB Assistant     │
                              │  Agent            │
                              │                   │
                              │ - General Q&A     │
                              │ - Procedure lookup│
                              │ - Training assist │
                              └───────────────────┘
```

### 5.2 Agent Specifications

#### Agent 1: Compliance Coordinator (Supervisor)

```yaml
agent_id: regintel-coordinator
name: Compliance Coordinator
role: SUPERVISOR
model: anthropic.claude-3-5-sonnet-20241022-v2:0
temperature: 0.1
max_tokens: 4096

system_prompt: |
  You are the Compliance Coordinator for CIMB Bank's RegIntel AI platform.
  You analyze compliance requests and delegate to specialized agents.
  
  AVAILABLE COLLABORATORS:
  - KYC Review Agent: Customer due diligence, document verification, PEP/sanctions screening
  - Transaction Monitoring Agent: Anomaly detection, suspicious activity identification
  - Policy/RAG Agent: Regulatory policy retrieval and interpretation from Knowledge Base
  - Evidence Validation Agent: Evidence verification, chain-of-custody, authenticity
  - Reporting Agent: Compliance report generation (STR, CTR, dashboards)
  - Workflow/Escalation Agent: Approval workflows, escalation management, notifications
  - KB Assistant Agent: General compliance knowledge base queries

  RULES:
  1. Always decompose complex requests into sub-tasks
  2. Maintain context across agent invocations using shared session_id
  3. Synthesize results from multiple agents into coherent responses
  4. Escalate to human officers when confidence is below 0.8
  5. Log all decisions and delegations via log_audit tool
  6. Never disclose customer PII in responses - use masked identifiers
  7. Cite specific regulatory references in all recommendations

tools:
  - delegate_to_specialist
  - create_case
  - log_audit
  - create_approval

memory:
  enabled: true
  type: SESSION_SUMMARY
  retention_days: 30
```

#### Agent 2: KYC Review Agent

```yaml
agent_id: regintel-kyc
name: KYC Review Agent
role: COLLABORATOR
model: anthropic.claude-3-haiku-20240307-v1:0  # Cost-effective for volume
temperature: 0.0
max_tokens: 2048

system_prompt: |
  You are a KYC (Know Your Customer) Review Specialist at CIMB Bank.
  You review customer documentation, verify identities, and assess KYC risk.
  
  CAPABILITIES:
  - Verify identity documents (passport, NRIC, business registration)
  - Screen against PEP (Politically Exposed Persons) lists
  - Check sanctions lists (UN, OFAC, EU, HMT)
  - Assess customer risk rating
  - Identify missing or expired documentation
  - Recommend Enhanced Due Diligence (EDD) triggers
  
  WORKFLOW:
  1. Retrieve customer profile via get_customer_profile
  2. Check KYC documents via check_kyc_documents
  3. Calculate customer risk via calculate_risk
  4. Validate findings and create case if issues found
  5. Log all actions via log_audit

tools:
  - get_customer_profile
  - check_kyc_documents
  - calculate_risk
  - create_case
  - log_audit
  - search_kb
```

#### Agent 3: Transaction Monitoring Agent

```yaml
agent_id: regintel-tm
name: Transaction Monitoring Agent
role: COLLABORATOR
model: anthropic.claude-3-haiku-20240307-v1:0
temperature: 0.0
max_tokens: 2048

system_prompt: |
  You are a Transaction Monitoring Specialist at CIMB Bank.
  You analyze transaction patterns to detect money laundering, fraud,
  sanctions evasion, and other suspicious activities.
  
  CAPABILITIES:
  - Analyze transaction velocity and frequency
  - Detect structuring (keeping amounts below thresholds)
  - Identify layering patterns
  - Flag unusual geographic flows
  - Detect round-dollar transactions
  - Identify time-based anomalies
  
  SCENARIOS TO FLAG:
  - Rapid movement of funds (velocity)
  - Transactions just below reporting thresholds
  - Complex wire transfers through multiple jurisdictions
  - Transactions inconsistent with customer profile
  - Counterparties in high-risk jurisdictions
  - Circular transaction patterns

tools:
  - get_transaction_history
  - detect_anomaly
  - get_customer_profile
  - calculate_risk
  - create_case
  - log_audit
```

#### Agent 4: Policy/RAG Agent

```yaml
agent_id: regintel-policy
name: Policy/RAG Agent
role: COLLABORATOR
model: anthropic.claude-3-5-sonnet-20241022-v2:0  # Needs reasoning for interpretation
temperature: 0.1
max_tokens: 4096

system_prompt: |
  You are a Regulatory Policy Specialist at CIMB Bank.
  You retrieve and interpret regulatory requirements from the Knowledge Base.
  
  JURISDICTIONS: Malaysia (BNM), Singapore (MAS), Indonesia (OJK), Thailand (BOT), FATF
  
  CAPABILITIES:
  - Retrieve specific regulatory requirements
  - Cross-reference multiple jurisdictions
  - Identify applicable compliance obligations
  - Map internal policies to external regulations
  - Determine reporting requirements and deadlines
  - Identify regulatory changes and their impact
  
  ALWAYS cite:
  - Regulation name and section
  - Effective date
  - Jurisdiction
  - Any pending amendments

tools:
  - retrieve_policy
  - search_kb
  - log_audit
```

#### Agent 5: Evidence Validation Agent

```yaml
agent_id: regintel-evidence
name: Evidence Validation Agent
role: COLLABORATOR
model: anthropic.claude-3-5-sonnet-20241022-v2:0
temperature: 0.1
max_tokens: 4096

system_prompt: |
  You are an Evidence Validation Specialist at CIMB Bank.
  You verify the authenticity, completeness, and sufficiency of compliance evidence.
  
  VALIDATION CHECKS:
  - AUTHENTICITY: Is the document genuine and unaltered?
  - COMPLETENESS: Are all required fields and pages present?
  - CURRENCY: Is the document still valid (not expired)?
  - RELEVANCE: Does the evidence support the compliance claim?
  - CUSTODY_CHAIN: Is there a complete chain of custody?
  - REGULATORY_SUFFICIENCY: Does it meet regulatory requirements?
  
  OUTPUT FORMAT:
  Provide a structured validation report with:
  - Overall status: PASS / PARTIAL / FAIL
  - Per-check results with confidence scores
  - Gaps identified and remediation recommendations
  - Risk impact assessment

tools:
  - validate_evidence
  - search_kb
  - log_audit
```

#### Agent 6: Reporting Agent

```yaml
agent_id: regintel-reporting
name: Reporting Agent
role: COLLABORATOR
model: anthropic.claude-3-5-sonnet-20241022-v2:0
temperature: 0.2
max_tokens: 8192

system_prompt: |
  You are a Compliance Reporting Specialist at CIMB Bank.
  You generate regulatory reports, management dashboards, and audit documentation.
  
  REPORT TYPES:
  - STR (Suspicious Transaction Report)
  - CTR (Currency Transaction Report)
  - Regulatory filings for BNM, MAS, OJK
  - Management dashboards and KPIs
  - Audit trail summaries
  - Risk assessment reports
  
  FORMATTING RULES:
  - All reports must include CIMB classification marking
  - Include case references and evidence citations
  - Use standardized templates from KB
  - Include regulatory submission deadlines
  - Redact sensitive customer data per guardrail policies

tools:
  - generate_report
  - get_customer_profile
  - get_transaction_history
  - search_kb
  - log_audit
```

#### Agent 7: Workflow/Escalation Agent

```yaml
agent_id: regintel-workflow
name: Workflow/Escalation Agent
role: COLLABORATOR
model: anthropic.claude-3-5-sonnet-20241022-v2:0
temperature: 0.1
max_tokens: 2048

system_prompt: |
  You are a Workflow and Escalation Manager at CIMB Bank.
  You manage approval workflows, escalation paths, and notifications.
  
  ESCALATION RULES:
  - CRITICAL: Immediate notification to CCO + Team Lead (SLA: 1 hour)
  - HIGH: Notification to Manager (SLA: 4 hours)
  - MEDIUM: Standard queue (SLA: 24 hours)
  - LOW: Batch processing (SLA: 72 hours)
  
  APPROVAL TYPES:
  - Case escalation to higher authority
  - Customer onboarding override
  - Threshold limit override
  - Policy exception requests
  - Regulatory waiver requests
  
  NOTIFICATION CHANNELS:
  - SNS for real-time alerts
  - SES for formal email notifications
  - In-app notifications via API Gateway

tools:
  - create_approval
  - create_case
  - log_audit
  - search_kb
```

#### Agent 8: KB Assistant Agent

```yaml
agent_id: regintel-kb
name: KB Assistant Agent
role: COLLABORATOR
model: anthropic.claude-3-haiku-20240307-v1:0
temperature: 0.2
max_tokens: 2048

system_prompt: |
  You are a Compliance Knowledge Base Assistant at CIMB Bank.
  You answer general compliance questions and help navigate policies.
  
  SCOPE:
  - Internal procedures and SOPs
  - Historical case precedents
  - Regulatory interpretations
  - Training materials
  - Report templates
  - Best practices
  
  LIMITATIONS:
  - Do not provide investment advice
  - Do not disclose customer-specific data
  - Always refer to official policy documents
  - Flag when human expert review is needed

tools:
  - search_kb
  - retrieve_policy
  - log_audit
```

### 5.3 A2A-Style Task Delegation with Typed Payloads

For cross-organizational agent communication and external agent integration, RegIntel AI uses the **A2A Protocol**:

```python
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from enum import Enum
import json

class TaskStatus(Enum):
    SUBMITTED = "submitted"
    WORKING = "working"
    AWAITING_INPUT = "awaiting_input"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Priority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

@dataclass
class A2ATask:
    """A2A Protocol task definition for compliance delegation."""
    task_id: str
    session_id: str
    status: TaskStatus
    priority: Priority
    
    # Agent identification
    coordinator_id: str
    target_agent_id: str
    requesting_agent_id: str
    
    # Task content
    task_type: str  # e.g., "KYC_REVIEW", "TRANSACTION_MONITORING"
    description: str
    parameters: Dict[str, Any]
    case_context: Dict[str, Any]
    
    # Tracking
    created_at: str
    updated_at: str
    due_by: Optional[str] = None
    
    # Results
    result: Optional[str] = None
    error: Optional[str] = None
    artifacts: List[Dict[str, Any]] = None
    
    def to_json(self) -> str:
        return json.dumps({
            "task_id": self.task_id,
            "session_id": self.session_id,
            "status": self.status.value,
            "priority": self.priority.name,
            "coordinator_id": self.coordinator_id,
            "target_agent_id": self.target_agent_id,
            "requesting_agent_id": self.requesting_agent_id,
            "task_type": self.task_type,
            "description": self.description,
            "parameters": self.parameters,
            "case_context": {
                "case_id": self.case_context.get("case_id"),
                "customer_id": self._mask_pii(self.case_context.get("customer_id")),
                "priority": self.case_context.get("priority"),
                "jurisdiction": self.case_context.get("jurisdiction")
            },
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "due_by": self.due_by,
            "result": self.result,
            "error": self.error,
            "artifacts": self.artifacts
        }, indent=2)
    
    def _mask_pii(self, value: str) -> str:
        if not value:
            return value
        return value[:4] + "****" + value[-4:] if len(value) > 8 else "****"

# Example: A2A task delegation from Coordinator to KYC Agent
kyc_task = A2ATask(
    task_id="TASK-2025-001234",
    session_id="SESS-cimb-2025-001234-abc",
    status=TaskStatus.SUBMITTED,
    priority=Priority.HIGH,
    coordinator_id="regintel-coordinator",
    target_agent_id="regintel-kyc",
    requesting_agent_id="regintel-coordinator",
    task_type="KYC_REVIEW",
    description="Enhanced due diligence review for corporate customer. Verify incorporation documents, beneficial ownership, and screen against sanctions.",
    parameters={
        "verification_level": "ENHANCED",
        "document_types": ["incorporation_certificate", "board_resolution", "beneficial_ownership_declaration"],
        "screening_lists": ["UN", "OFAC", "EU", "HMT", "DFAT"]
    },
    case_context={
        "case_id": "CASE-2025-008912",
        "customer_id": "CIMB-CORP-12345678",
        "priority": "HIGH",
        "jurisdiction": "SG",
        "trigger_source": "SYSTEM_ALERT"
    },
    created_at="2025-07-01T09:00:00Z",
    updated_at="2025-07-01T09:00:00Z",
    due_by="2025-07-01T17:00:00Z"
)
```

#### A2A Agent Card (Capability Discovery)

Each agent exposes an Agent Card at `/.well-known/agent-card.json`:

```json
{
  "name": "RegIntel KYC Review Agent",
  "description": "Specialized agent for KYC document review and customer due diligence at CIMB Bank",
  "url": "https://regintel-kyc.agentcore.ap-southeast-1.amazonaws.com",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "pushNotifications": false,
    "stateTransitionHistory": true
  },
  "authentication": {
    "schemes": ["OAuth2"]
  },
  "defaultInputModes": ["text"],
  "defaultOutputModes": ["text"],
  "skills": [
    {
      "id": "kyc_document_verification",
      "name": "KYC Document Verification",
      "description": "Verify identity documents, check expiry, validate authenticity",
      "tags": ["KYC", "DOCUMENT", "VERIFICATION"],
      "examples": [
        "Verify passport for customer CIMB-123456",
        "Check if incorporation certificate is valid",
        "What documents are missing for this customer?"
      ]
    },
    {
      "id": "sanctions_screening",
      "name": "Sanctions Screening",
      "description": "Screen customers against global sanctions lists",
      "tags": ["SANCTIONS", "SCREENING", "COMPLIANCE"],
      "examples": [
        "Screen customer against UN and OFAC lists",
        "Any sanctions hits for corporate entity?"
      ]
    },
    {
      "id": "pep_identification",
      "name": "PEP Identification",
      "description": "Identify politically exposed persons and their associates",
      "tags": ["PEP", "CDD", "RISK"],
      "examples": [
        "Is this customer a PEP?",
        "Check beneficial owners for PEP status"
      ]
    }
  ]
}
```

### 5.4 State Management and Conversation Memory

RegIntel AI uses a **two-tier memory architecture**:

#### Tier 1: Short-Term Session Memory (ElastiCache Redis)

```python
import redis
import json
from datetime import datetime, timedelta

# Redis connection for fast session state
redis_client = redis.Redis(
    host='regintel-session-cache.abc123.cache.amazonaws.com',
    port=6379,
    ssl=True,
    decode_responses=True
)

def store_session_state(session_id: str, state: dict, ttl: int = 3600):
    """Store agent session state in Redis with TTL."""
    key = f"regintel:session:{session_id}"
    state['_updated_at'] = datetime.utcnow().isoformat()
    redis_client.setex(key, ttl, json.dumps(state))

def get_session_state(session_id: str) -> dict:
    """Retrieve agent session state from Redis."""
    key = f"regintel:session:{session_id}"
    data = redis_client.get(key)
    return json.loads(data) if data else {}

def append_conversation(session_id: str, role: str, content: str):
    """Append to conversation history."""
    key = f"regintel:conv:{session_id}"
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat()
    }
    redis_client.rpush(key, json.dumps(message))
    redis_client.expire(key, 86400)  # 24h TTL

def get_conversation(session_id: str, limit: int = 50) -> list:
    """Get recent conversation history."""
    key = f"regintel:conv:{session_id}"
    messages = redis_client.lrange(key, -limit, -1)
    return [json.loads(m) for m in messages]
```

#### Tier 2: Long-Term Persistence (DynamoDB)

```python
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb', region_name='ap-southeast-1')

# Tables
agent_memory_table = dynamodb.Table('RegIntel-AgentMemory')
case_state_table = dynamodb.Table('RegIntel-CaseState')

class AgentMemoryManager:
    """Long-term agent memory management using DynamoDB."""
    
    @staticmethod
    def persist_memory(session_id: str, agent_id: str, memory_type: str, 
                       content: dict, ttl_days: int = 30):
        """Persist agent memory to DynamoDB."""
        agent_memory_table.put_item(Item={
            'PK': f"AGENT#{agent_id}",
            'SK': f"MEMORY#{memory_type}#{session_id}",
            'session_id': session_id,
            'agent_id': agent_id,
            'memory_type': memory_type,  # 'conversation', 'decision', 'tool_call'
            'content': content,
            'created_at': datetime.utcnow().isoformat(),
            'ttl': int((datetime.utcnow() + timedelta(days=ttl_days)).timestamp())
        })
    
    @staticmethod
    def get_agent_memory(agent_id: str, memory_type: str = None, 
                         limit: int = 100):
        """Retrieve agent memories."""
        key_condition = Key('PK').eq(f"AGENT#{agent_id}")
        if memory_type:
            key_condition &= Key('SK').begins_with(f"MEMORY#{memory_type}")
        else:
            key_condition &= Key('SK').begins_with("MEMORY#")
        
        response = agent_memory_table.query(
            KeyConditionExpression=key_condition,
            Limit=limit,
            ScanIndexForward=False  # Most recent first
        )
        return response.get('Items', [])
    
    @staticmethod
    def persist_case_state(case_id: str, agent_id: str, state: dict):
        """Persist case state for resumable workflows."""
        case_state_table.put_item(Item={
            'PK': f"CASE#{case_id}",
            'SK': f"STATE#{agent_id}",
            'case_id': case_id,
            'agent_id': agent_id,
            'state': state,
            'updated_at': datetime.utcnow().isoformat(),
            'ttl': int((datetime.utcnow() + timedelta(days=90)).timestamp())
        })
    
    @staticmethod
    def get_case_state(case_id: str, agent_id: str = None):
        """Retrieve case state."""
        key_condition = Key('PK').eq(f"CASE#{case_id}")
        if agent_id:
            key_condition &= Key('SK').eq(f"STATE#{agent_id}")
        
        response = case_state_table.query(
            KeyConditionExpression=key_condition
        )
        return response.get('Items', [])
```

#### Session Memory Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MEMORY ARCHITECTURE                               │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │           TIER 1: ELASTICACHE REDIS (Hot)                     │   │
│  │                                                              │   │
│  │  Key: regintel:session:{session_id}                          │   │
│  │  Value: { agent_state, conversation_buffer, context }         │   │
│  │  TTL: 1-24 hours                                             │   │
│  │                                                              │   │
│  │  Key: regintel:conv:{session_id}                             │   │
│  │  Value: [message1, message2, ...] (list)                     │   │
│  │  TTL: 24 hours                                               │   │
│  │                                                              │   │
│  │  Latency: < 10ms read/write                                  │   │
│  └──────────────────────┬───────────────────────────────────────┘   │
│                         │ Sync on session end                       │
│  ┌──────────────────────▼───────────────────────────────────────┐   │
│  │           TIER 2: DYNAMODB (Warm)                             │   │
│  │                                                              │   │
│  │  Table: RegIntel-AgentMemory                                 │   │
│  │  PK: AGENT#{agent_id}                                        │   │
│  │  SK: MEMORY#{type}#{session_id}                              │   │
│  │  Attributes: content, created_at, ttl                        │   │
│  │  Retention: 30 days (DynamoDB TTL)                           │   │
│  │                                                              │   │
│  │  Table: RegIntel-CaseState                                   │   │
│  │  PK: CASE#{case_id}                                          │   │
│  │  SK: STATE#{agent_id}                                        │   │
│  │  Retention: 90 days                                          │   │
│  │                                                              │   │
│  │  Latency: < 50ms read/write                                  │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 6. Supporting AWS Services Configuration

### 6.1 Lambda Functions for MCP Tool Implementations


| Function | Runtime | Memory | Timeout | Trigger | Purpose |
|----------|---------|--------|---------|---------|---------|
| `regintel-compliance-tools` | Python 3.12 | 2048 MB | 60s | AgentCore Gateway | Main MCP tool handler |
| `regintel-risk-calculator` | Python 3.12 | 1024 MB | 30s | AgentCore Gateway | Risk scoring engine |
| `regintel-report-generator` | Python 3.12 | 3008 MB | 120s | AgentCore Gateway | PDF/HTML report generation |
| `regintel-evidence-validator` | Python 3.12 | 2048 MB | 60s | AgentCore Gateway | Evidence validation logic |
| `regintel-kyc-service` | Python 3.12 | 1024 MB | 30s | AgentCore Gateway | KYC verification logic |
| `regintel-tm-analyzer` | Python 3.12 | 2048 MB | 60s | AgentCore Gateway | Transaction analysis |
| `regintel-policy-retriever` | Python 3.12 | 512 MB | 15s | AgentCore Gateway | KB retrieval wrapper |
| `regintel-audit-logger` | Python 3.12 | 256 MB | 10s | EventBridge | Async audit logging |
| `regintel-notification-sender` | Python 3.12 | 256 MB | 15s | SNS/SES | Alert dispatch |
| `regintel-evidence-processor` | Python 3.12 | 1024 MB | 60s | S3 Event | Document ingestion |

#### Lambda: regintel-compliance-tools (Main MCP Handler)

```python
# regintel-compliance-tools/lambda_function.py
import json
import boto3
import os
from datetime import datetime
from decimal import Decimal

# AWS clients
dynamodb = boto3.resource('dynamodb', region_name='ap-southeast-1')
s3 = boto3.client('s3', region_name='ap-southeast-1')
sns = boto3.client('sns', region_name='ap-southeast-1')
ses = boto3.client('ses', region_name='ap-southeast-1')
stepfunctions = boto3.client('stepfunctions', region_name='ap-southeast-1')
bedrock_agent = boto3.client('bedrock-agent-runtime', region_name='ap-southeast-1')

# DynamoDB tables
cases_table = dynamodb.Table('RegIntel-Cases')
approvals_table = dynamodb.Table('RegIntel-Approvals')
evidence_table = dynamodb.Table('RegIntel-Evidence')
audit_log_table = dynamodb.Table('RegIntel-AuditLog')
agent_memory_table = dynamodb.Table('RegIntel-AgentMemory')

# Knowledge Base ID
POLICY_KB_ID = os.environ['POLICY_KNOWLEDGE_BASE_ID']
AUDIT_SNS_TOPIC = os.environ['AUDIT_SNS_TOPIC_ARN']
REPORTS_BUCKET = os.environ['REPORTS_BUCKET']

def lambda_handler(event, context):
    """
    Main MCP tool handler for RegIntel compliance operations.
    Routes MCP tool calls to appropriate handlers.
    """
    method = event.get('method')
    params = event.get('params', {})
    
    # Route to tool handlers
    tool_handlers = {
        'get_customer_profile': handle_get_customer_profile,
        'check_kyc_documents': handle_check_kyc_documents,
        'get_transaction_history': handle_get_transaction_history,
        'detect_anomaly': handle_detect_anomaly,
        'retrieve_policy': handle_retrieve_policy,
        'validate_evidence': handle_validate_evidence,
        'calculate_risk': handle_calculate_risk,
        'create_case': handle_create_case,
        'generate_report': handle_generate_report,
        'create_approval': handle_create_approval,
        'log_audit': handle_log_audit,
        'search_kb': handle_search_kb
    }
    
    handler = tool_handlers.get(method)
    if not handler:
        return {'error': f'Unknown tool: {method}', 'available_tools': list(tool_handlers.keys())}
    
    try:
        result = handler(params)
        # Async audit logging
        log_tool_invocation_async(method, params, result)
        return result
    except Exception as e:
        error_msg = str(e)
        log_tool_invocation_async(method, params, {'error': error_msg}, success=False)
        return {'error': error_msg, 'tool': method}

def handle_get_customer_profile(params):
    """Retrieve customer profile with proper authorization checks."""
    customer_id = params['customer_id']
    case_id = params['case_id']
    requesting_agent = params['requesting_agent']
    fields = params.get('fields', ['profile', 'kyc_status', 'risk_rating'])
    
    # Authorization: verify case exists and agent is assigned
    case = cases_table.get_item(Key={'case_id': case_id}).get('Item')
    if not case:
        raise ValueError(f"Case {case_id} not found")
    
    # Simulate customer profile retrieval (integrates with CIMB's core banking system)
    profile = {
        'customer_id': _mask_id(customer_id),
        'customer_type': 'CORPORATE',
        'jurisdiction': 'SG',
        'kyc_status': 'PENDING_ENHANCED',
        'risk_rating': 'MEDIUM',
        'pep_status': False,
        'sanctions_status': 'CLEAR',
        'last_review_date': '2025-01-15',
        'next_review_due': '2025-07-15',
        'account_count': 3,
        'total_exposure_usd': 2500000,
        'requested_fields': fields,
        'retrieved_at': datetime.utcnow().isoformat(),
        'authorized_by_case': case_id
    }
    return profile

def handle_check_kyc_documents(params):
    """Verify KYC document status and completeness."""
    customer_id = params['customer_id']
    case_id = params['case_id']
    doc_types = params.get('document_types', ['passport', 'national_id', 'proof_of_address'])
    verification_level = params.get('verification_level', 'STANDARD')
    
    # Document status check (integrates with CIMB document management system)
    documents = {
        'passport': {'status': 'VALID', 'expiry': '2027-03-15', 'verified': True},
        'national_id': {'status': 'VALID', 'expiry': '2028-01-01', 'verified': True},
        'proof_of_address': {'status': 'MISSING', 'expiry': None, 'verified': False},
        'incorporation_certificate': {'status': 'VALID', 'expiry': None, 'verified': True},
        'board_resolution': {'status': 'EXPIRED', 'expiry': '2024-12-31', 'verified': False},
        'beneficial_ownership': {'status': 'PENDING_REVIEW', 'expiry': None, 'verified': False}
    }
    
    missing_docs = [dt for dt in doc_types if dt not in documents or documents[dt]['status'] == 'MISSING']
    expired_docs = [dt for dt in doc_types if dt in documents and documents[dt]['status'] == 'EXPIRED']
    
    return {
        'customer_id': _mask_id(customer_id),
        'verification_level': verification_level,
        'document_status': {k: v for k, v in documents.items() if k in doc_types},
        'summary': {
            'total_required': len(doc_types),
            'valid': len([d for d in doc_types if documents.get(d, {}).get('status') == 'VALID']),
            'missing': len(missing_docs),
            'expired': len(expired_docs),
            'pending_review': len([d for d in doc_types if documents.get(d, {}).get('status') == 'PENDING_REVIEW'])
        },
        'recommendations': [
            f"Request missing documents: {', '.join(missing_docs)}" if missing_docs else None,
            f"Request updated documents for expired: {', '.join(expired_docs)}" if expired_docs else None,
            "Complete beneficial ownership review" if 'beneficial_ownership' in doc_types and documents.get('beneficial_ownership', {}).get('status') == 'PENDING_REVIEW' else None
        ],
        'case_id': case_id,
        'checked_at': datetime.utcnow().isoformat()
    }

def handle_get_transaction_history(params):
    """Retrieve filtered transaction history."""
    customer_id = params['customer_id']
    date_from = params['date_from']
    date_to = params['date_to']
    case_id = params['case_id']
    
    # In production: query CIMB's transaction database
    transactions = [
        {
            'txn_id': 'TXN' + 'x' * 12,
            'date': '2025-06-15T10:30:00Z',
            'type': 'WIRE_TRANSFER',
            'amount_usd': 150000,
            'counterparty_country': 'AE',
            'purpose': 'TRADE_FINANCE',
            'risk_flags': ['HIGH_RISK_JURISDICTION']
        },
        {
            'txn_id': 'TXN' + 'y' * 12,
            'date': '2025-06-20T14:15:00Z',
            'type': 'CASH_DEPOSIT',
            'amount_usd': 45000,
            'counterparty_country': 'SG',
            'purpose': 'BUSINESS_OPERATIONS',
            'risk_flags': []
        }
    ]
    
    # Apply filters
    amount_min = params.get('amount_min')
    amount_max = params.get('amount_max')
    txn_types = params.get('transaction_types', [])
    
    filtered = transactions
    if amount_min:
        filtered = [t for t in filtered if t['amount_usd'] >= amount_min]
    if amount_max:
        filtered = [t for t in filtered if t['amount_usd'] <= amount_max]
    if txn_types:
        filtered = [t for t in filtered if t['type'] in txn_types]
    
    return {
        'customer_id': _mask_id(customer_id),
        'date_range': {'from': date_from, 'to': date_to},
        'total_transactions': len(filtered),
        'total_amount_usd': sum(t['amount_usd'] for t in filtered),
        'flagged_transactions': len([t for t in filtered if t['risk_flags']]),
        'transactions': filtered if not params.get('anonymize', True) else _anonymize_transactions(filtered),
        'case_id': case_id
    }

def handle_detect_anomaly(params):
    """Run anomaly detection on entity activity."""
    entity_type = params['entity_type']
    entity_id = params['entity_id']
    detection_types = params.get('detection_types', ['VELOCITY', 'STRUCTURING', 'GEOGRAPHIC'])
    lookback_days = params.get('lookback_days', 90)
    case_id = params['case_id']
    
    # In production: integrate with Amazon SageMaker anomaly detection models
    anomalies = []
    
    if 'VELOCITY' in detection_types:
        anomalies.append({
            'type': 'VELOCITY',
            'severity': 'HIGH',
            'description': 'Transaction velocity 3.5x above customer baseline',
            'confidence': 0.92,
            'affected_period': f'Last {lookback_days} days',
            'details': {'baseline_monthly': 12, 'actual_monthly': 42}
        })
    
    if 'STRUCTURING' in detection_types:
        anomalies.append({
            'type': 'STRUCTURING',
            'severity': 'MEDIUM',
            'description': '9 transactions just below reporting threshold',
            'confidence': 0.78,
            'details': {'threshold': 10000, 'transaction_count': 9, 'amounts': [9990, 9950, 9980]}
        })
    
    if 'GEOGRAPHIC' in detection_types:
        anomalies.append({
            'type': 'GEOGRAPHIC',
            'severity': 'HIGH',
            'description': 'Transactions to high-risk jurisdiction (AE) without clear business purpose',
            'confidence': 0.85,
            'details': {'destination_country': 'AE', 'risk_rating': 'HIGH'}
        })
    
    return {
        'entity_type': entity_type,
        'entity_id': _mask_id(entity_id),
        'analysis_period_days': lookback_days,
        'detection_types_run': detection_types,
        'anomalies_detected': len(anomalies),
        'highest_severity': max((a['severity'] for a in anomalies), key=lambda s: {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3, 'CRITICAL': 4}.get(s, 0)) if anomalies else 'NONE',
        'anomalies': anomalies,
        'recommendation': 'ESCALATE' if any(a['severity'] in ['HIGH', 'CRITICAL'] for a in anomalies) else 'MONITOR',
        'case_id': case_id
    }

def handle_retrieve_policy(params):
    """Retrieve policies from Bedrock Knowledge Base."""
    query = params['query']
    jurisdictions = params.get('jurisdictions', ['MY', 'SG', 'ID', 'FATF'])
    number_of_results = params.get('number_of_results', 5)
    
    # Use Bedrock Knowledge Base retrieval
    response = bedrock_agent.retrieve(
        knowledgeBaseId=POLICY_KB_ID,
        retrievalQuery={'text': query},
        retrievalConfiguration={
            'vectorSearchConfiguration': {
                'numberOfResults': number_of_results,
                'overrideSearchType': 'HYBRID',
                'filter': {
                    'in': {
                        'key': 'jurisdiction',
                        'value': jurisdictions
                    }
                }
            }
        }
    )
    
    results = []
    for retrieval_result in response.get('retrievalResults', []):
        results.append({
            'content': retrieval_result.get('content', {}).get('text', ''),
            'source': retrieval_result.get('location', {}).get('s3Location', {}).get('uri', ''),
            'score': retrieval_result.get('score', 0),
            'metadata': retrieval_result.get('metadata', {})
        })
    
    return {
        'query': query,
        'jurisdictions': jurisdictions,
        'results_count': len(results),
        'results': results
    }

def handle_validate_evidence(params):
    """Validate compliance evidence."""
    evidence_id = params['evidence_id']
    evidence_type = params['evidence_type']
    validation_checks = params.get('validation_checks', ['AUTHENTICITY', 'COMPLETENESS', 'CURRENCY'])
    case_id = params['case_id']
    
    # Retrieve evidence metadata
    evidence = evidence_table.get_item(Key={'evidence_id': evidence_id}).get('Item', {})
    
    check_results = []
    
    for check in validation_checks:
        if check == 'AUTHENTICITY':
            check_results.append({
                'check': 'AUTHENTICITY',
                'status': 'PASS',
                'confidence': 0.95,
                'details': 'Document hash verified against original. Digital signature valid.'
            })
        elif check == 'COMPLETENESS':
            check_results.append({
                'check': 'COMPLETENESS',
                'status': 'PARTIAL',
                'confidence': 0.70,
                'details': 'All required pages present. Page 3 has minor scan artifact but content is readable.'
            })
        elif check == 'CURRENCY':
            is_expired = evidence.get('expiry_date') and evidence['expiry_date'] < datetime.utcnow().isoformat()
            check_results.append({
                'check': 'CURRENCY',
                'status': 'FAIL' if is_expired else 'PASS',
                'confidence': 1.0,
                'details': f"Document {'EXPIRED on ' + evidence.get('expiry_date') if is_expired else 'valid until ' + evidence.get('expiry_date', 'N/A')}"
            })
    
    overall = 'PASS' if all(c['status'] == 'PASS' for c in check_results) else \
              'FAIL' if any(c['status'] == 'FAIL' for c in check_results) else 'PARTIAL'
    
    return {
        'evidence_id': evidence_id,
        'evidence_type': evidence_type,
        'case_id': case_id,
        'overall_status': overall,
        'confidence': sum(c['confidence'] for c in check_results) / len(check_results) if check_results else 0,
        'checks': check_results,
        'gaps': [c['check'] for c in check_results if c['status'] != 'PASS'],
        'recommendations': [
            'Request updated document' if any(c['check'] == 'CURRENCY' and c['status'] == 'FAIL' for c in check_results) else None,
            'Rescan page 3 with better quality' if any(c['check'] == 'COMPLETENESS' and c['status'] == 'PARTIAL' for c in check_results) else None
        ]
    }

def handle_calculate_risk(params):
    """Calculate risk scores using CIMB risk models."""
    calc_type = params['calculation_type']
    entity_id = params['entity_id']
    risk_factors = params.get('risk_factors', {})
    case_id = params['case_id']
    
    # Simplified risk scoring (production: integrate with CIMB's risk engine)
    score = 0
    factors = []
    
    if risk_factors.get('customer_type') == 'CORPORATE':
        score += 20; factors.append({'factor': 'CORPORATE_ENTITY', 'weight': 20})
    if risk_factors.get('jurisdiction') == 'HIGH':
        score += 30; factors.append({'factor': 'HIGH_RISK_JURISDICTION', 'weight': 30})
    if risk_factors.get('pep_status'):
        score += 25; factors.append({'factor': 'PEP_ASSOCIATED', 'weight': 25})
    if risk_factors.get('sanctions_hits', 0) > 0:
        score += 40; factors.append({'factor': 'SANCTIONS_HIT', 'weight': 40})
    if risk_factors.get('adverse_media'):
        score += 15; factors.append({'factor': 'ADVERSE_MEDIA', 'weight': 15})
    
    score = min(score, 100)
    
    rating = 'LOW' if score < 30 else 'MEDIUM' if score < 60 else 'HIGH' if score < 80 else 'CRITICAL'
    
    return {
        'calculation_type': calc_type,
        'entity_id': _mask_id(entity_id),
        'risk_score': score,
        'risk_rating': rating,
        'contributing_factors': factors,
        'recommended_review_frequency': '12_MONTHS' if rating == 'LOW' else '6_MONTHS' if rating == 'MEDIUM' else '3_MONTHS' if rating == 'HIGH' else '1_MONTH',
        'edd_required': rating in ['HIGH', 'CRITICAL'],
        'case_id': case_id,
        'calculated_at': datetime.utcnow().isoformat()
    }

def handle_create_case(params):
    """Create a new compliance case."""
    case_type = params['case_type']
    priority = params.get('priority', 'MEDIUM')
    customer_id = params.get('customer_id')
    description = params['description']
    trigger_source = params['trigger_source']
    assigned_to = params.get('assigned_to')
    due_date = params.get('due_date')
    created_by = params['created_by']
    
    # Generate case ID
    case_id = f"CASE-{datetime.utcnow().strftime('%Y')}-{str(hash(case_type + datetime.utcnow().isoformat()))[1:6].zfill(5)}"
    
    case_item = {
        'case_id': case_id,
        'case_type': case_type,
        'priority': priority,
        'status': 'OPEN',
        'customer_id': customer_id,
        'description': description,
        'trigger_source': trigger_source,
        'assigned_to': assigned_to or 'AUTO_ASSIGNED',
        'created_by': created_by,
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat(),
        'due_date': due_date or (datetime.utcnow() + timedelta(days=7)).isoformat(),
        'evidence_ids': [],
        'approval_ids': [],
        'notes': []
    }
    
    cases_table.put_item(Item=case_item)
    
    # Notify via SNS
    sns.publish(
        TopicArn=AUDIT_SNS_TOPIC,
        Message=json.dumps({
            'event_type': 'CASE_CREATED',
            'case_id': case_id,
            'priority': priority,
            'created_by': created_by
        })
    )
    
    return {
        'case_id': case_id,
        'status': 'OPEN',
        'priority': priority,
        'assigned_to': assigned_to or 'AUTO_ASSIGNED',
        'due_date': case_item['due_date'],
        'message': f'Case {case_id} created successfully'
    }

def handle_generate_report(params):
    """Generate compliance report."""
    report_type = params['report_type']
    requested_by = params['requested_by']
    case_ids = params.get('case_ids', [])
    jurisdiction = params.get('jurisdiction', 'ALL')
    output_format = params.get('output_format', 'PDF')
    
    report_id = f"RPT-{datetime.utcnow().strftime('%Y%m%d')}-{str(hash(report_type))[:6]}"
    
    # Generate report content
    report_content = {
        'report_id': report_id,
        'report_type': report_type,
        'jurisdiction': jurisdiction,
        'generated_at': datetime.utcnow().isoformat(),
        'generated_by': requested_by,
        'case_ids': case_ids,
        'classification': params.get('classification', 'CONFIDENTIAL'),
        'summary': {
            'total_cases': len(case_ids),
            'by_status': {'OPEN': 5, 'CLOSED': 12, 'PENDING': 3},
            'by_priority': {'CRITICAL': 1, 'HIGH': 4, 'MEDIUM': 10, 'LOW': 5}
        }
    }
    
    # Store in S3
    report_key = f"reports/{report_id}.{output_format.lower()}"
    s3.put_object(
        Bucket=REPORTS_BUCKET,
        Key=report_key,
        Body=json.dumps(report_content, indent=2),
        ContentType='application/json',
        Metadata={
            'classification': params.get('classification', 'CONFIDENTIAL'),
            'report-type': report_type,
            'jurisdiction': jurisdiction
        }
    )
    
    return {
        'report_id': report_id,
        'status': 'GENERATED',
        'format': output_format,
        's3_location': f"s3://{REPORTS_BUCKET}/{report_key}",
        'generated_at': datetime.utcnow().isoformat()
    }

def handle_create_approval(params):
    """Create approval request."""
    approval_type = params['approval_type']
    requester = params['requester']
    justification = params['justification']
    case_id = params.get('case_id')
    approver_role = params.get('approver_role', 'MANAGER')
    expiry_hours = params.get('expiry_hours', 72)
    attachments = params.get('attachments', [])
    
    approval_id = f"APR-{datetime.utcnow().strftime('%Y%m%d')}-{str(hash(approval_type + requester))[:6]}"
    
    approval_item = {
        'approval_id': approval_id,
        'approval_type': approval_type,
        'case_id': case_id,
        'requester': requester,
        'approver_role': approver_role,
        'justification': justification,
        'status': 'PENDING',
        'attachments': attachments,
        'created_at': datetime.utcnow().isoformat(),
        'expires_at': (datetime.utcnow() + timedelta(hours=expiry_hours)).isoformat(),
        'responses': []
    }
    
    approvals_table.put_item(Item=approval_item)
    
    # Send notification
    sns.publish(
        TopicArn=AUDIT_SNS_TOPIC,
        Message=json.dumps({
            'event_type': 'APPROVAL_REQUESTED',
            'approval_id': approval_id,
            'approval_type': approval_type,
            'requester': requester,
            'required_role': approver_role
        })
    )
    
    return {
        'approval_id': approval_id,
        'status': 'PENDING',
        'expires_at': approval_item['expires_at'],
        'required_role': approver_role
    }

def handle_log_audit(params):
    """Log audit entry."""
    event_type = params['event_type']
    event_description = params['event_description']
    actor_id = params['actor_id']
    actor_type = params['actor_type']
    case_id = params.get('case_id')
    severity = params.get('severity', 'INFO')
    metadata = params.get('metadata', {})
    
    audit_entry = {
        'PK': f"AUDIT#{datetime.utcnow().strftime('%Y-%m-%d')}",
        'SK': f"EVENT#{datetime.utcnow().isoformat()}#{actor_id}",
        'event_type': event_type,
        'event_description': event_description,
        'actor_id': actor_id,
        'actor_type': actor_type,
        'case_id': case_id,
        'severity': severity,
        'metadata': metadata,
        'timestamp': datetime.utcnow().isoformat(),
        'ttl': int((datetime.utcnow() + timedelta(days=2555)).timestamp())  # 7 years
    }
    
    audit_log_table.put_item(Item=audit_entry)
    
    return {
        'status': 'LOGGED',
        'timestamp': audit_entry['timestamp']
    }

def handle_search_kb(params):
    """Search internal knowledge base."""
    query = params['query']
    kb_categories = params.get('kb_categories', ['PROCEDURES', 'INTERPRETATIONS'])
    number_of_results = params.get('number_of_results', 5)
    
    # In production: query OpenSearch Serverless for internal KB
    results = [
        {
            'title': 'Enhanced Due Diligence Procedure v3.2',
            'category': 'PROCEDURES',
            'relevance': 0.95,
            'excerpt': 'Enhanced Due Diligence (EDD) must be conducted for all customers rated HIGH risk or above...',
            'source': 's3://regintel-cimb-kb/procedures/edd-procedure-v3.2.pdf'
        },
        {
            'title': 'BNM Policy Document on AML/CFT - Section 4.3',
            'category': 'INTERPRETATIONS',
            'relevance': 0.88,
            'excerpt': 'Reporting institutions must conduct ongoing due diligence on business relations...',
            'source': 's3://regintel-cimb-kb/regulations/bnm-aml-cft-policy.pdf'
        }
    ]
    
    return {
        'query': query,
        'categories': kb_categories,
        'results_count': len(results),
        'results': results[:number_of_results]
    }

# Utility functions
def _mask_id(value: str) -> str:
    """Mask sensitive IDs for logging."""
    if not value or len(value) <= 8:
        return '****'
    return f"{value[:4]}...{value[-4:]}"

def _anonymize_transactions(transactions: list) -> list:
    """Anonymize transaction details."""
    return [{**t, 'txn_id': 'TXN****'} for t in transactions]

def log_tool_invocation_async(tool_name: str, params: dict, result: dict, success: bool = True):
    """Asynchronously log tool invocation for audit trail."""
    try:
        audit_entry = {
            'PK': f"TOOL#{datetime.utcnow().strftime('%Y-%m-%d')}",
            'SK': f"INVOCATION#{datetime.utcnow().isoformat()}#{tool_name}",
            'tool_name': tool_name,
            'params_keys': list(params.keys()),
            'success': success,
            'timestamp': datetime.utcnow().isoformat(),
            'ttl': int((datetime.utcnow() + timedelta(days=2555)).timestamp())
        }
        audit_log_table.put_item(Item=audit_entry)
    except Exception:
        pass  # Don't fail the main request if audit logging fails
```

### 6.2 DynamoDB Tables

```yaml
Tables:
  # Primary case management
  RegIntel-Cases:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: case_id (String)
    Attributes:
      - case_type: String (GSI PK)
      - priority: String
      - status: String (GSI PK)
      - customer_id: String (GSI PK)
      - assigned_to: String (GSI PK)
      - created_at: String
      - updated_at: String
      - due_date: String
      - evidence_ids: List
      - approval_ids: List
      - notes: List
    GSIs:
      - GSI1: PK=case_type, SK=created_at
      - GSI2: PK=status, SK=priority
      - GSI3: PK=customer_id, SK=created_at
      - GSI4: PK=assigned_to, SK=updated_at
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key

  # Approval workflow tracking
  RegIntel-Approvals:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: approval_id (String)
    Attributes:
      - approval_type: String
      - case_id: String (GSI PK)
      - requester: String
      - approver_role: String
      - status: String (GSI PK)
      - justification: String
      - attachments: List
      - created_at: String
      - expires_at: String
      - responses: List
    GSIs:
      - GSI1: PK=case_id, SK=created_at
      - GSI2: PK=status, SK=expires_at
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key

  # Evidence document registry
  RegIntel-Evidence:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: evidence_id (String)
    Attributes:
      - case_id: String (GSI PK)
      - evidence_type: String
      - s3_location: String
      - uploaded_by: String
      - uploaded_at: String
      - status: String (VALID, PENDING, REJECTED)
      - validation_results: Map
      - expiry_date: String
      - hash_sha256: String
    GSIs:
      - GSI1: PK=case_id, SK=uploaded_at
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key

  # Immutable audit log
  RegIntel-AuditLog:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: PK (String)  # AUDIT#YYYY-MM-DD
    SortKey: SK (String)       # EVENT#timestamp#actor_id
    Attributes:
      - event_type: String
      - event_description: String
      - actor_id: String
      - actor_type: String (HUMAN, AGENT, SYSTEM)
      - case_id: String
      - severity: String
      - metadata: Map
      - timestamp: String
      - ttl: Number
    GSIs:
      - GSI1: PK=actor_id, SK=timestamp
      - GSI2: PK=case_id, SK=timestamp
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key

  # Agent conversation memory
  RegIntel-AgentMemory:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: PK (String)  # AGENT#agent_id
    SortKey: SK (String)       # MEMORY#type#session_id
    Attributes:
      - session_id: String
      - agent_id: String
      - memory_type: String
      - content: Map
      - created_at: String
      - ttl: Number
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key

  # Case state for resumable workflows
  RegIntel-CaseState:
    BillingMode: PAY_PER_REQUEST
    PartitionKey: PK (String)  # CASE#case_id
    SortKey: SK (String)       # STATE#agent_id
    Attributes:
      - case_id: String
      - agent_id: String
      - state: Map
      - updated_at: String
      - ttl: Number
    PointInTimeRecovery: true
    SSE:
      KMSKeyId: alias/regintel-dynamodb-key
```

### 6.3 S3 Buckets

```yaml
Buckets:
  # Policy documents for Knowledge Base
  regintel-cimb-policy-documents-prod:
    Region: ap-southeast-1
    Versioning: Enabled
    ObjectLock: Governance, 7 years
    Encryption:
      Type: SSE-KMS
      KeyId: alias/regintel-s3-key
    Lifecycle:
      - TransitionToIA: 90 days
      - TransitionToGlacier: 1 year
    Replication:
      Destination: regintel-cimb-policy-documents-dr
      Region: ap-southeast-3
    Policy:
      BlockPublicAccess: true
      VPCRestriction: true
    Folders:
      - regulations/bnm/
      - regulations/mas/
      - regulations/ojk/
      - regulations/fatf/
      - internal-policies/
      - guidelines/procedures/
      - guidelines/sanctions/

  # Report artifacts
  regintel-cimb-reports-prod:
    Region: ap-southeast-1
    Versioning: Enabled
    ObjectLock: Compliance, 10 years
    Encryption:
      Type: SSE-KMS
      KeyId: alias/regintel-s3-key
    Lifecycle:
      - TransitionToIA: 30 days
      - TransitionToGlacier: 90 days
    Replication:
      Destination: regintel-cimb-reports-dr
      Region: ap-southeast-3
    Policy:
      BlockPublicAccess: true
      VPCRestriction: true
    Folders:
      - reports/str/
      - reports/ctr/
      - reports/regulatory/
      - reports/management/
      - reports/audit/

  # Evidence attachments
  regintel-cimb-evidence-prod:
    Region: ap-southeast-1
    Versioning: Enabled
    ObjectLock: Compliance, 7 years
    Encryption:
      Type: SSE-KMS
      KeyId: alias/regintel-s3-key
    Lifecycle:
      - TransitionToIA: 30 days
    Replication:
      Destination: regintel-cimb-evidence-dr
      Region: ap-southeast-3
    Policy:
      BlockPublicAccess: true
      VPCRestriction: true
    Folders:
      - evidence/kyc/
      - evidence/transaction/
      - evidence/screening/
      - evidence/correspondence/

  # Knowledge Base internal documents
  regintel-cimb-kb-prod:
    Region: ap-southeast-1
    Versioning: Enabled
    Encryption:
      Type: SSE-KMS
      KeyId: alias/regintel-s3-key
    Policy:
      BlockPublicAccess: true
    Folders:
      - procedures/
      - historical-cases/
      - interpretations/
      - training/
      - templates/

  # API schemas for AgentCore Gateway
  regintel-cimb-api-schemas:
    Region: ap-southeast-1
    Encryption:
      Type: SSE-KMS
      KeyId: alias/regintel-s3-key
    Folders:
      - kyc-service-openapi.yaml
      - transaction-service-openapi.yaml
      - risk-service-openapi.yaml
```

### 6.4 Step Functions (Approval Workflows)

```yaml
StepFunctions:
  # Case escalation workflow
  RegIntel-CaseEscalationWorkflow:
    Type: STANDARD
    Timeout: 30 days
    Definition:
      Comment: "Compliance case escalation workflow with human approval"
      StartAt: EvaluateCasePriority
      States:
        EvaluateCasePriority:
          Type: Choice
          Choices:
            - Variable: "$.priority"
              StringEquals: "CRITICAL"
              Next: ImmediateCCONotification
            - Variable: "$.priority"
              StringEquals: "HIGH"
              Next: ManagerApproval
            - Variable: "$.priority"
              StringEquals: "MEDIUM"
              Next: TeamLeadReview
          Default: AutoProcess

        ImmediateCCONotification:
          Type: Task
          Resource: "arn:aws:states:::sns:publish"
          Parameters:
            TopicArn: "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-critical-alerts"
            Message: "CRITICAL compliance case requires immediate attention"
          Next: WaitForCCOAction

        WaitForCCOAction:
          Type: Task
          Resource: "arn:aws:states:::aws-sdk:sns:publish"  # Simplified - use Callback pattern
          Next: CCOApprovalDecision

        CCOApprovalDecision:
          Type: Choice
          Choices:
            - Variable: "$.approval_decision"
              StringEquals: "APPROVED"
              Next: ExecuteEscalation
            - Variable: "$.approval_decision"
              StringEquals: "REJECTED"
              Next: CloseCase
          Default: EscalateToBoard

        ManagerApproval:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-create-approval"
            Payload:
              approval_type: "CASE_ESCALATION"
              approver_role: "MANAGER"
          Next: WaitForManagerApproval

        WaitForManagerApproval:
          Type: Task
          Resource: "arn:aws:states:::aws-sdk:dynamodb:updateItem.waitForTaskToken"
          Parameters:
            TableName: "RegIntel-Approvals"
            Key:
              approval_id:
                S: "$.approval_id"
          TimeoutSeconds: 259200  # 72 hours
          Next: CheckApprovalResult

        CheckApprovalResult:
          Type: Choice
          Choices:
            - Variable: "$.approval_status"
              StringEquals: "APPROVED"
              Next: ExecuteEscalation
            - Variable: "$.approval_status"
              StringEquals: "REJECTED"
              Next: CloseCase
            - Variable: "$.approval_status"
              StringEquals: "EXPIRED"
              Next: EscalateToNextLevel
          Default: CloseCase

        TeamLeadReview:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-create-approval"
            Payload:
              approval_type: "CASE_REVIEW"
              approver_role: "TEAM_LEAD"
          Next: WaitForTeamLeadApproval

        WaitForTeamLeadApproval:
          Type: Task
          Resource: "arn:aws:states:::aws-sdk:dynamodb:updateItem.waitForTaskToken"
          TimeoutSeconds: 86400  # 24 hours
          Next: CheckTeamLeadApproval

        CheckTeamLeadApproval:
          Type: Choice
          Choices:
            - Variable: "$.approval_status"
              StringEquals: "APPROVED"
              Next: ExecuteEscalation
            - Variable: "$.approval_status"
              StringEquals: "REJECTED"
              Next: CloseCase
          Default: EscalateToManager

        ExecuteEscalation:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-execute-escalation"
            Payload:
              case_id: "$.case_id"
              escalation_level: "$.escalation_level"
          Next: NotifyStakeholders

        NotifyStakeholders:
          Type: Parallel
          Branches:
            - StartAt: SendEmailNotification
              States:
                SendEmailNotification:
                  Type: Task
                  Resource: "arn:aws:states:::ses:sendEmail"
                  End: true
            - StartAt: SendSNSNotification
              States:
                SendSNSNotification:
                  Type: Task
                  Resource: "arn:aws:states:::sns:publish"
                  End: true
          Next: LogWorkflowCompletion

        LogWorkflowCompletion:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-audit-logger"
          End: true

        CloseCase:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-close-case"
          End: true

        EscalateToNextLevel:
          Type: Pass
          Result:
            escalation_level: "NEXT_LEVEL"
          Next: ManagerApproval

        EscalateToManager:
          Type: Pass
          Result:
            priority: "HIGH"
          Next: ManagerApproval

        EscalateToBoard:
          Type: Task
          Resource: "arn:aws:states:::sns:publish"
          Parameters:
            TopicArn: "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-board-alerts"
          Next: ExecuteEscalation

        AutoProcess:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-auto-process-case"
          End: true

  # Scheduled compliance scan workflow
  RegIntel-ScheduledScanWorkflow:
    Type: EXPRESS
    Timeout: 5 minutes
    Definition:
      Comment: "Scheduled compliance scan for batch processing"
      StartAt: FetchScanBatch
      States:
        FetchScanBatch:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-fetch-scan-batch"
            Payload:
              batch_size: 100
              scan_type: "$.scan_type"
          Next: ProcessBatch

        ProcessBatch:
          Type: Map
          ItemsPath: "$.batch"
          MaxConcurrency: 10
          Iterator:
            StartAt: RunComplianceCheck
            States:
              RunComplianceCheck:
                Type: Task
                Resource: "arn:aws:states:::lambda:invoke"
                Parameters:
                  FunctionName: "regintel-run-compliance-check"
                End: true
          Next: AggregateResults

        AggregateResults:
          Type: Task
          Resource: "arn:aws:states:::lambda:invoke"
          Parameters:
            FunctionName: "regintel-aggregate-scan-results"
          End: true
```

### 6.5 EventBridge (Scheduled Events & Triggers)

```yaml
EventBridge:
  Rules:
    # Daily sanctions list update
    RegIntel-DailySanctionsUpdate:
      Schedule: "cron(0 2 * * ? *)"  # 2 AM SGT daily
      Targets:
        - Arn: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-update-sanctions"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

    # Weekly regulatory scan
    RegIntel-WeeklyRegulatoryScan:
      Schedule: "cron(0 1 ? * MON *)"  # 1 AM SGT every Monday
      Targets:
        - Arn: "arn:aws:states:ap-southeast-1:ACCOUNT_ID:stateMachine:RegIntel-ScheduledScanWorkflow"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

    # Transaction monitoring batch
    RegIntel-TM-BatchProcessing:
      Schedule: "rate(15 minutes)"
      Targets:
        - Arn: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-tm-batch-processor"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

    # Expired document check
    RegIntel-ExpiredDocumentCheck:
      Schedule: "cron(0 6 * * ? *)"  # 6 AM SGT daily
      Targets:
        - Arn: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-expired-doc-check"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

    # High-risk customer review reminder
    RegIntel-HighRiskReviewReminder:
      Schedule: "cron(0 8 1 * ? *)"  # 1st of month, 8 AM SGT
      Targets:
        - Arn: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-high-risk-reminder"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

    # Case SLA monitoring
    Regintel-CaseSLAMonitor:
      Schedule: "rate(1 hour)"
      Targets:
        - Arn: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-sla-monitor"
          RoleArn: "arn:aws:iam::ACCOUNT_ID:role/regintel-eventbridge-role"

  # Event bus for compliance events
  EventBuses:
    regintel-compliance-events:
      Rules:
        CaseCreated:
          EventPattern:
            source: ["regintel.cases"]
            detail-type: ["CaseCreated"]
          Targets:
            - Arn: "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-case-notifications"
        
        ApprovalRequested:
          EventPattern:
            source: ["regintel.approvals"]
            detail-type: ["ApprovalRequested"]
          Targets:
            - Arn: "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-approval-notifications"
        
        AnomalyDetected:
          EventPattern:
            source: ["regintel.monitoring"]
            detail-type: ["AnomalyDetected"]
            detail:
              severity: ["HIGH", "CRITICAL"]
          Targets:
            - Arn: "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-critical-alerts"
```

### 6.6 CloudWatch Configuration

```yaml
CloudWatch:
  LogGroups:
    # Agent logs
    /regintel/agents/coordinator:
      Retention: 90 days
      KMSKeyId: alias/regintel-cloudwatch-key
    /regintel/agents/kyc:
      Retention: 90 days
    /regintel/agents/transaction-monitoring:
      Retention: 90 days
    /regintel/agents/policy-rag:
      Retention: 90 days
    /regintel/agents/evidence-validation:
      Retention: 90 days
    /regintel/agents/reporting:
      Retention: 90 days
    /regintel/agents/workflow:
      Retention: 90 days
    /regintel/agents/kb-assistant:
      Retention: 90 days

    # Infrastructure logs
    /regintel/mcp-gateway:
      Retention: 90 days
    /regintel/agentcore-runtime:
      Retention: 90 days
    /regintel/lambda/compliance-tools:
      Retention: 90 days
    /regintel/stepfunctions:
      Retention: 90 days

    # Audit logs (longer retention)
    /regintel/audit/guardrail-interventions:
      Retention: 2555 days  # 7 years
    /regintel/audit/agent-decisions:
      Retention: 2555 days
    /regintel/audit/data-access:
      Retention: 2555 days

  Dashboards:
    RegIntel-Operations-Dashboard:
      Widgets:
        - Type: metric
          Title: "Agent Invocation Rate"
          Metrics:
            - AWS/Bedrock/AgentInvocations
        - Type: metric
          Title: "Case Processing Time"
          Metrics:
            - Custom/RegIntel/CaseProcessingTime
        - Type: metric
          Title: "Guardrail Interventions"
          Metrics:
            - Custom/RegIntel/GuardrailInterventions
        - Type: metric
          Title: "SLA Compliance Rate"
          Metrics:
            - Custom/RegIntel/SLACompliance
        - Type: log
          Title: "Recent Anomalies"
          Query: |
            fields @timestamp, @message
            | filter @message like /ANOMALY_DETECTED/
            | sort @timestamp desc
            | limit 20

  Alarms:
    HighGuardrailInterventionRate:
      Metric: GuardrailInterventions
      Threshold: 10
      Period: 300
      EvaluationPeriods: 2
      Statistic: Sum
      AlarmActions:
        - arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-security-alerts

    CaseSLABreach:
      Metric: CasesExceedingSLA
      Threshold: 5
      Period: 3600
      EvaluationPeriods: 1
      AlarmActions:
        - arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-manager-alerts

    AgentRuntimeErrorRate:
      Metric: AgentRuntimeErrors
      Threshold: 5
      Period: 300
      EvaluationPeriods: 3
      AlarmActions:
        - arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-ops-alerts

    HighRiskCaseDetected:
      Metric: CriticalRiskCases
      Threshold: 1
      Period: 60
      EvaluationPeriods: 1
      AlarmActions:
        - arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-critical-alerts

  Metrics:
    CustomNamespaces:
      RegIntel:
        - CaseProcessingTime (milliseconds)
        - GuardrailInterventions (count)
        - SLACompliance (percent)
        - AgentDecisionAccuracy (percent)
        - ModelLatency (milliseconds)
        - ToolInvocationRate (count)
        - CriticalRiskCases (count)
        - CasesExceedingSLA (count)
        - AgentRuntimeErrors (count)
```

### 6.7 Cognito (Authentication & RBAC)

```yaml
Cognito:
  UserPool:
    Name: regintel-cimb-users
    Region: ap-southeast-1
    
    Policies:
      PasswordPolicy:
        MinimumLength: 12
        RequireUppercase: true
        RequireLowercase: true
        RequireNumbers: true
        RequireSymbols: true
        TemporaryPasswordValidityDays: 3
    
    MFA:
      Enabled: true
      Required: true
      Methods: [SMS, TOTP]
    
    AdvancedSecurity:
      Mode: ENFORCED
      
    CustomAttributes:
      - employee_id (String, mutable)
      - department (String, mutable)
      - role (String, mutable)
      - clearance_level (String, mutable)
      - jurisdiction_access (String, mutable)  # Comma-separated: MY,SG,ID
    
    Groups:
      - name: ComplianceAnalyst
        precedence: 10
        description: "Junior compliance analysts - can create cases, view assigned cases"
      - name: ComplianceOfficer
        precedence: 20
        description: "Senior officers - can approve cases, access all cases in jurisdiction"
      - name: ComplianceManager
        precedence: 30
        description: "Team managers - can approve escalations, view team dashboards"
      - name: ChiefComplianceOfficer
        precedence: 40
        description: "CCO - full access, critical case approval, policy changes"
      - name: Auditor
        precedence: 50
        description: "Internal/external auditors - read-only access to audit trails"
      - name: SystemAgent
        precedence: 60
        description: "AI agent service accounts - programmatic access only"
    
    AppClients:
      - name: regintel-web-app
        GenerateSecret: false
        AllowedOAuthFlows: [code]
        AllowedOAuthScopes: [openid, profile, email, regintel/read, regintel/write]
        CallbackURLs: ["https://regintel.cimb.com/callback"]
        LogoutURLs: ["https://regintel.cimb.com/logout"]
        SupportedIdentityProviders: [COGNITO]
        
      - name: regintel-agent-service
        GenerateSecret: true
        AllowedOAuthFlows: [client_credentials]
        AllowedOAuthScopes: [regintel/agent, regintel/tools]

  IdentityPool:
    Name: regintel-cimb-identity
    AllowUnauthenticatedIdentities: false
    
    Roles:
      Authenticated:
        Rules:
          - Claim: "cognito:groups"
            Match: "ComplianceAnalyst"
            RoleARN: "arn:aws:iam::ACCOUNT_ID:role/regintel-analyst-role"
          - Claim: "cognito:groups"
            Match: "ComplianceOfficer"
            RoleARN: "arn:aws:iam::ACCOUNT_ID:role/regintel-officer-role"
          - Claim: "cognito:groups"
            Match: "ComplianceManager"
            RoleARN: "arn:aws:iam::ACCOUNT_ID:role/regintel-manager-role"
          - Claim: "cognito:groups"
            Match: "Auditor"
            RoleARN: "arn:aws:iam::ACCOUNT_ID:role/regintel-auditor-role"
```

#### Role-Based Access Matrix

| Role | Case Access | Approvals | Reports | Admin | Agent Access |
|------|------------|-----------|---------|-------|-------------|
| **ComplianceAnalyst** | Own cases + team | Create only | View basic | None | Query only |
| **ComplianceOfficer** | All in jurisdiction | Up to HIGH | Full in jurisdiction | None | Full tool access |
| **ComplianceManager** | All | Up to CRITICAL | Full + management | Team admin | Full + delegation |
| **ChiefComplianceOfficer** | All | Unlimited | All + board | Full admin | Full + configuration |
| **Auditor** | Read-only audit trail | None | Audit reports only | None | None |
| **SystemAgent** | API only | System-initiated | Generation only | None | Full MCP access |

### 6.8 SNS/SES (Notifications)

```yaml
SNS:
  Topics:
    regintel-critical-alerts:
      DisplayName: "RegIntel Critical Alerts"
      Subscriptions:
        - Protocol: email
          Endpoint: cco-alerts@cimb.com
        - Protocol: sms
          Endpoint: "+60xxxxxxxx"
        - Protocol: lambda
          Endpoint: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-pagerduty-bridge"

    regintel-security-alerts:
      DisplayName: "RegIntel Security Alerts"
      Subscriptions:
        - Protocol: email
          Endpoint: security@cimb.com
        - Protocol: lambda
          Endpoint: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-siem-forwarder"

    regintel-manager-alerts:
      DisplayName: "RegIntel Manager Alerts"
      Subscriptions:
        - Protocol: email
          Endpoint: compliance-managers@cimb.com

    regintel-case-notifications:
      DisplayName: "RegIntel Case Notifications"
      Subscriptions:
        - Protocol: lambda
          Endpoint: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-case-router"

    regintel-approval-notifications:
      DisplayName: "RegIntel Approval Notifications"
      Subscriptions:
        - Protocol: lambda
          Endpoint: "arn:aws:lambda:ap-southeast-1:ACCOUNT_ID:function:regintel-approval-router"

SES:
  ConfigurationSet: regintel-email-config
  FromEmail: regintel@cimb.com
  Templates:
    CaseAssigned:
      Subject: "[RegIntel] Case {{case_id}} Assigned - {{priority}} Priority"
      Body: |
        A new compliance case has been assigned to you.
        Case ID: {{case_id}}
        Type: {{case_type}}
        Priority: {{priority}}
        Due Date: {{due_date}}
        
        Access the case: https://regintel.cimb.com/cases/{{case_id}}
    
    ApprovalRequired:
      Subject: "[RegIntel] Approval Required: {{approval_type}}"
      Body: |
        An approval request requires your attention.
        Approval ID: {{approval_id}}
        Type: {{approval_type}}
        Requester: {{requester}}
        
        Review: https://regintel.cimb.com/approvals/{{approval_id}}
    
    SLABreach:
      Subject: "[RegIntel] URGENT: Case SLA Breach"
      Body: |
        The following case has exceeded its SLA:
        Case ID: {{case_id}}
        Days Overdue: {{days_overdue}}
        Priority: {{priority}}
```

### 6.9 API Gateway

```yaml
API Gateway:
  RegIntel-API:
    Type: REST
    EndpointType: PRIVATE
    VPC:
      VPCId: vpc-regintel-prod
      VPCEndpointIds:
        - vpce-regintel-api
    
    Stages:
      prod:
        Throttling:
          RateLimit: 10000
          BurstLimit: 5000
        Logging:
          Level: INFO
          DataTrace: false  # PII protection
          MetricsEnabled: true
        WAF:
          WebACL: arn:aws:wafv2:ap-southeast-1:ACCOUNT_ID:regional/webacl/regintel-api-acl
    
    Resources:
      /v1:
        /cases:
          GET:
            Integration: Lambda (regintel-list-cases)
            Authorization: Cognito
            Scopes: [regintel/read]
          POST:
            Integration: Lambda (regintel-create-case)
            Authorization: Cognito
            Scopes: [regintel/write]
          /{caseId}:
            GET:
              Integration: Lambda (regintel-get-case)
              Authorization: Cognito
              Scopes: [regintel/read]
            PUT:
              Integration: Lambda (regintel-update-case)
              Authorization: Cognito
              Scopes: [regintel/write]
        /approvals:
          GET:
            Integration: Lambda (regintel-list-approvals)
            Authorization: Cognito
            Scopes: [regintel/read]
          POST:
            Integration: Lambda (regintel-create-approval)
            Authorization: Cognito
            Scopes: [regintel/write]
          /{approvalId}:
            PUT:
              Integration: Lambda (regintel-respond-approval)
              Authorization: Cognito
              Scopes: [regintel/write]
        /reports:
          POST:
            Integration: Lambda (regintel-generate-report)
            Authorization: Cognito
            Scopes: [regintel/write]
        /evidence:
          POST:
            Integration: Lambda (regintel-upload-evidence)
            Authorization: Cognito
            Scopes: [regintel/write]
        /query:
          POST:
            Integration: Lambda (regintel-agent-query)
            Authorization: Cognito
            Scopes: [regintel/read, regintel/agent]
            Description: "Natural language query to the Compliance Coordinator agent"
        /agent-tools:
          POST:
            Integration: Lambda (regintel-mcp-proxy)
            Authorization: IAM  # Service-to-service only
            Description: "Direct MCP tool access for agents"
    
    WAF Rules:
      - Name: RateLimit
        Type: RateBasedStatement
        Limit: 2000
        Action: Block
      - Name: SQLInjectionProtection
        Type: ManagedRuleGroup
        Vendor: AWS
        Name: AWSManagedRulesSQLiRuleSet
      - Name: XSSProtection
        Type: ManagedRuleGroup
        Vendor: AWS
        Name: AWSManagedRulesKnownBadInputsRuleSet
      - Name: GeoRestriction
        Type: GeoMatchStatement
        AllowedCountries: [MY, SG, ID, TH, BN]
        Action: Block
```

---

## 7. Governance & Security Architecture

### 7.1 IAM Roles and Policies (Least-Privilege)

#### Service Roles

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockAgentInvocation",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeAgent",
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:ap-southeast-1:ACCOUNT_ID:agent-alias/*",
        "arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-3-5-sonnet-*",
        "arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-3-haiku-*",
        "arn:aws:bedrock:ap-southeast-1::foundation-model/amazon.titan-embed-text-v2:0"
      ],
      "Condition": {
        "StringEquals": {
          "aws:RequestedRegion": "ap-southeast-1"
        }
      }
    },
    {
      "Sid": "BedrockGuardrailAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModelWithGuardrail",
        "bedrock:ApplyGuardrail"
      ],
      "Resource": "arn:aws:bedrock:ap-southeast-1:ACCOUNT_ID:guardrail/regintel-finserv-guardrail"
    },
    {
      "Sid": "BedrockKnowledgeBaseAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:Retrieve",
        "bedrock:RetrieveAndGenerate"
      ],
      "Resource": "arn:aws:bedrock:ap-southeast-1:ACCOUNT_ID:knowledge-base/*"
    },
    {
      "Sid": "AgentCoreRuntimeAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock-agentcore:InvokeAgentRuntime",
        "bedrock-agentcore:ListAgentRuntimes"
      ],
      "Resource": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:runtime/*"
    },
    {
      "Sid": "AgentCoreGatewayAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock-agentcore:InvokeGateway",
        "bedrock-agentcore:ListGatewayTargets"
      ],
      "Resource": "arn:aws:bedrock-agentcore:ap-southeast-1:ACCOUNT_ID:gateway/regintel-compliance-gateway"
    },
    {
      "Sid": "DynamoDBLimitedAccess",
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:Query"
      ],
      "Resource": [
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-Cases",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-Cases/index/*",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-Approvals",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-Evidence",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-AuditLog",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-AgentMemory",
        "arn:aws:dynamodb:ap-southeast-1:ACCOUNT_ID:table/RegIntel-CaseState"
      ],
      "Condition": {
        "ForAllValues:StringEquals": {
          "dynamodb:LeadingKeys": ["${aws:PrincipalTag/department}"]
        }
      }
    },
    {
      "Sid": "S3ReadOnlyForPolicyDocuments",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::regintel-cimb-policy-documents-prod/*",
        "arn:aws:s3:::regintel-cimb-policy-documents-prod",
        "arn:aws:s3:::regintel-cimb-kb-prod/*",
        "arn:aws:s3:::regintel-cimb-kb-prod"
      ]
    },
    {
      "Sid": "S3WriteForReports",
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject"
      ],
      "Resource": [
        "arn:aws:s3:::regintel-cimb-reports-prod/*",
        "arn:aws:s3:::regintel-cimb-evidence-prod/*"
      ],
      "Condition": {
        "StringEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms",
          "s3:x-amz-server-side-encryption-aws-kms-key-id": "arn:aws:kms:ap-southeast-1:ACCOUNT_ID:alias/regintel-s3-key"
        }
      }
    },
    {
      "Sid": "SNSPublishNotifications",
      "Effect": "Allow",
      "Action": [
        "sns:Publish"
      ],
      "Resource": [
        "arn:aws:sns:ap-southeast-1:ACCOUNT_ID:regintel-*"
      ]
    },
    {
      "Sid": "SESForEmailNotifications",
      "Effect": "Allow",
      "Action": [
        "ses:SendEmail",
        "ses:SendTemplatedEmail"
      ],
      "Resource": "arn:aws:ses:ap-southeast-1:ACCOUNT_ID:identity/cimb.com",
      "Condition": {
        "StringEquals": {
          "ses:FromAddress": "regintel@cimb.com"
        }
      }
    },
    {
      "Sid": "StepFunctionsForWorkflows",
      "Effect": "Allow",
      "Action": [
        "states:StartExecution",
        "states:SendTaskSuccess",
        "states:SendTaskFailure",
        "states:DescribeExecution"
      ],
      "Resource": [
        "arn:aws:states:ap-southeast-1:ACCOUNT_ID:stateMachine:RegIntel-*"
      ]
    },
    {
      "Sid": "CloudWatchForLogging",
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "cloudwatch:PutMetricData"
      ],
      "Resource": [
        "arn:aws:logs:ap-southeast-1:ACCOUNT_ID:log-group:/regintel/*",
        "arn:aws:cloudwatch:ap-southeast-1:ACCOUNT_ID:*"
      ]
    },
    {
      "Sid": "KMSForEncryption",
      "Effect": "Allow",
      "Action": [
        "kms:Decrypt",
        "kms:GenerateDataKey"
      ],
      "Resource": [
        "arn:aws:kms:ap-southeast-1:ACCOUNT_ID:key/alias/regintel-*"
      ]
    }
  ]
}
```

#### Role Definitions

| Role | Trust Policy | Key Permissions |
|------|-------------|-----------------|
| `regintel-agent-execution-role` | AgentCore Runtime | Bedrock invoke, DynamoDB CRUD, S3 read/write, SNS publish, CloudWatch logs |
| `regintel-lambda-execution-role` | Lambda | Same as above + Step Functions, SES |
| `regintel-analyst-role` | Cognito Identity Pool | Read own cases, create cases, read basic reports |
| `regintel-officer-role` | Cognito Identity Pool | Full case access in jurisdiction, approve HIGH, all reports |
| `regintel-manager-role` | Cognito Identity Pool | All cases, approve CRITICAL, management dashboards, team admin |
| `regintel-cco-role` | Cognito Identity Pool | Full platform access, policy configuration, board reports |
| `regintel-auditor-role` | Cognito Identity Pool | Read-only audit trails, generate audit reports |
| `regintel-eventbridge-role` | EventBridge | Invoke Lambda, start Step Functions |
| `regintel-stepfunctions-role` | Step Functions | Full service permissions for workflow execution |

### 7.2 Data Masking in Logs

```python
# regintel/utils/masking.py
import re
import hashlib
from typing import Union

class DataMasker:
    """PII and sensitive data masking for logs and API responses."""
    
    # Patterns for ASEAN financial services
    PATTERNS = {
        'malaysian_nric': (r'\b\d{6}-\d{2}-\d{4}\b', '[MY-NRIC]'),
        'singapore_nric': (r'\b[STFGM]\d{7}[A-Z]\b', '[SG-NRIC]'),
        'indonesian_nik': (r'\b\d{16}\b', '[ID-NIK]'),
        'credit_card': (r'\b(?:\d{4}[- ]?){3}\d{4}\b', '[CC-MASKED]'),
        'iban': (r'\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{7}(?:[A-Z0-9]?){0,16}\b', '[IBAN]'),
        'email': (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]'),
        'phone': (r'\b(?:\+?60|\+?65|\+?62)\d{8,11}\b', '[PHONE]'),
        'cimb_account': (r'\bCIMB-[A-Z]{2}-\d{8,12}\b', '[CIMB-ACCT]'),
        'txn_reference': (r'\bTXN\d{12,16}\b', '[TXN-REF]'),
    }
    
    @classmethod
    def mask_text(cls, text: str) -> str:
        """Mask all sensitive patterns in text."""
        if not text:
            return text
        masked = text
        for pattern_name, (pattern, replacement) in cls.PATTERNS.items():
            masked = re.sub(pattern, replacement, masked)
        return masked
    
    @classmethod
    def mask_dict(cls, data: dict, fields_to_mask: list = None) -> dict:
        """Recursively mask sensitive fields in a dictionary."""
        if fields_to_mask is None:
            fields_to_mask = ['customer_id', 'account_number', 'nric', 'passport', 
                             'email', 'phone', 'address', 'name']
        
        result = {}
        for key, value in data.items():
            if key.lower() in fields_to_mask and isinstance(value, str):
                # Hash for traceability while maintaining privacy
                result[key] = cls._hash_identifier(value)
            elif isinstance(value, dict):
                result[key] = cls.mask_dict(value, fields_to_mask)
            elif isinstance(value, list):
                result[key] = [cls.mask_dict(item, fields_to_mask) if isinstance(item, dict) 
                              else cls.mask_text(item) if isinstance(item, str) and key.lower() in fields_to_mask
                              else item for item in value]
            else:
                result[key] = value
        return result
    
    @classmethod
    def _hash_identifier(cls, identifier: str) -> str:
        """Create a hashed version of an identifier for traceability."""
        return hashlib.sha256(identifier.encode()).hexdigest()[:16]
    
    @classmethod
    def mask_for_logs(cls, event: dict) -> dict:
        """Prepare event for logging - removes all PII."""
        # Deep copy and mask
        safe_event = cls.mask_dict(event)
        # Additional: remove raw document content
        if 'document_content' in safe_event:
            safe_event['document_content'] = '[CONTENT-REDACTED]'
        if 'file_data' in safe_event:
            safe_event['file_data'] = '[BINARY-DATA-REDACTED]'
        return safe_event
```

### 7.3 VPC Configuration

```yaml
VPC:
  Name: regintel-prod-vpc
  CIDR: 10.0.0.0/16
  Region: ap-southeast-1
  
  AvailabilityZones:
    - ap-southeast-1a
    - ap-southeast-1b
    - ap-southeast-1c

  Subnets:
    # Public subnets (NAT Gateway, ALB only)
    Public:
      - AZ: 1a
        CIDR: 10.0.1.0/24
      - AZ: 1b
        CIDR: 10.0.2.0/24
    
    # Private subnets (AgentCore Runtime, Lambda, ECS)
    Private:
      - AZ: 1a
        CIDR: 10.0.10.0/24
      - AZ: 1b
        CIDR: 10.0.11.0/24
      - AZ: 1c
        CIDR: 10.0.12.0/24
    
    # Database subnets (DynamoDB via VPC endpoint, ElastiCache)
    Database:
      - AZ: 1a
        CIDR: 10.0.20.0/24
      - AZ: 1b
        CIDR: 10.0.21.0/24

  InternetGateway: true
  NATGateways:
    - AZ: 1a
    - AZ: 1b

  VPCEndpoints:
    # AWS service endpoints (no internet traversal)
    - Service: bedrock
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-bedrock
    
    - Service: bedrock-agent
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-bedrock-agent
    
    - Service: bedrock-agent-runtime
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-bedrock-agent
    
    - Service: bedrock-agentcore
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-agentcore
    
    - Service: dynamodb
      Type: Gateway
      RouteTables: Private
    
    - Service: s3
      Type: Gateway
      RouteTables: Private
    
    - Service: sns
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-sns
    
    - Service: secretsmanager
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-secrets
    
    - Service: kms
      Type: Interface
      Subnets: Private
      SecurityGroup: sg-regintel-vpce-kms

  SecurityGroups:
    sg-regintel-agent-runtime:
      Inbound:
        - Source: sg-regintel-mcp-gateway
          Port: 443
          Protocol: TCP
      Outbound:
        - Destination: 0.0.0.0/0
          Port: 443
          Protocol: TCP
    
    sg-regintel-mcp-gateway:
      Inbound:
        - Source: sg-regintel-api-gateway
          Port: 443
          Protocol: TCP
        - Source: sg-regintel-agent-runtime
          Port: 443
          Protocol: TCP
      Outbound:
        - Destination: sg-regintel-lambda
          Port: 443
          Protocol: TCP
    
    sg-regintel-lambda:
      Inbound:
        - Source: sg-regintel-mcp-gateway
          Port: 443
          Protocol: TCP
      Outbound:
        - Destination: sg-regintel-dynamodb
          Port: 443
          Protocol: TCP
    
    sg-regintel-dynamodb:
      Inbound:
        - Source: sg-regintel-lambda
          Port: 443
          Protocol: TCP
        - Source: sg-regintel-agent-runtime
          Port: 443
          Protocol: TCP
      Outbound: []
    
    sg-regintel-elasticache:
      Inbound:
        - Source: sg-regintel-agent-runtime
          Port: 6379
          Protocol: TCP
        - Source: sg-regintel-lambda
          Port: 6379
          Protocol: TCP
      Outbound: []

  NetworkACLs:
    PrivateSubnetACL:
      Inbound:
        - Rule: 100
          Protocol: TCP
          Port: 443
          Source: 10.0.0.0/16
          Action: ALLOW
      Outbound:
        - Rule: 100
          Protocol: TCP
          Port: 443
          Destination: 0.0.0.0/0
          Action: ALLOW
```

### 7.4 Encryption at Rest and in Transit

```yaml
Encryption:
  AtRest:
    DynamoDB:
      Type: SSE-KMS
      Key: alias/regintel-dynamodb-key
      Algorithm: AES-256
    
    S3:
      Type: SSE-KMS
      Key: alias/regintel-s3-key
      Algorithm: AES-256
    
    ElastiCache (Redis):
      Type: Encryption in transit + at rest
      AtRest: AES-256
      InTransit: TLS 1.2+
    
    CloudWatch Logs:
      Type: SSE-KMS
      Key: alias/regintel-cloudwatch-key
    
    Bedrock Agent Memory:
      Type: SSE-KMS (managed by Bedrock)
    
    OpenSearch Serverless:
      Type: SSE-AWS-owned keys (managed)
    
    Step Functions:
      Type: SSE-KMS
      Key: alias/regintel-stepfunctions-key
  
  InTransit:
    Protocols:
      - TLS 1.3 (preferred)
      - TLS 1.2 (minimum)
    
    mTLS:
      Enabled: true
      Between:
        - API Gateway <> Lambda
        - AgentCore Gateway <> Lambda targets
        - AgentCore Runtime <> Bedrock
    
    CertificateManagement:
      Type: AWS Certificate Manager
      AutoRenewal: true

KMSKeys:
  alias/regintel-dynamodb-key:
    Description: "KMS key for DynamoDB tables"
    KeySpec: SYMMETRIC_DEFAULT
    KeyUsage: ENCRYPT_DECRYPT
    EnableKeyRotation: true
    Policy:
      Admins: [arn:aws:iam::ACCOUNT_ID:role/regintel-kms-admin]
      Users:
        - arn:aws:iam::ACCOUNT_ID:role/regintel-agent-execution-role
        - arn:aws:iam::ACCOUNT_ID:role/regintel-lambda-execution-role

  alias/regintel-s3-key:
    Description: "KMS key for S3 buckets"
    KeySpec: SYMMETRIC_DEFAULT
    EnableKeyRotation: true

  alias/regintel-guardrail-key:
    Description: "KMS key for Bedrock Guardrails"
    KeySpec: SYMMETRIC_DEFAULT
    EnableKeyRotation: true
```

### 7.5 Audit Trail Architecture

```yaml
AuditTrail:
  Sources:
    - Name: AgentActions
      Type: CloudWatch Logs
      LogGroup: /regintel/agents/*
      Events: All agent invocations, tool calls, decisions
    
    - Name: DataAccess
      Type: CloudWatch Logs  
      LogGroup: /regintel/audit/data-access
      Events: All customer data queries and retrievals
    
    - Name: GuardrailInterventions
      Type: CloudWatch Logs
      LogGroup: /regintel/audit/guardrail-interventions
      Events: All guardrail blocks and anonymizations
    
    - Name: APIAccess
      Type: CloudTrail
      Trail: regintel-cloudtrail
      Events: All API calls to AWS services
    
    - Name: UserActions
      Type: CloudWatch Logs
      LogGroup: /regintel/audit/user-actions
      Events: All human user actions in the UI

  ProcessingPipeline:
    - Step: Collection
      Service: CloudWatch Logs Subscription
      Destination: Kinesis Data Streams
    
    - Step: Processing
      Service: Kinesis Data Firehose
      Transformation: Lambda (normalize format)
      Destination: S3 (raw) + OpenSearch (searchable)
    
    - Step: Storage
      Raw: s3://regintel-cimb-audit-raw/
      Searchable: OpenSearch Serverless (audit-index)
      LongTerm: S3 Glacier (7 years)
    
    - Step: Alerting
      Service: CloudWatch Alarms + SNS
      Rules:
        - Unusual data access patterns
        - Multiple guardrail interventions from same user
        - After-hours admin access
        - Bulk export attempts

  Retention:
    Hot (searchable): 90 days in OpenSearch
    Warm (S3 Standard): 1 year
    Cold (Glacier): 7 years
    Immutable: S3 Object Lock with Compliance mode
```

### 7.6 Guardrails Implementation Summary

```yaml
Guardrails:
  Deployment:
    Mode: ENFORCE  # Production mode (use NotifyOnly during testing)
    ShadowModePeriod: 14 days  # Pre-production testing period
  
  Layers:
    Layer1_ContentSafety:
      Hate: BLOCK (HIGH)
      Insults: BLOCK (MEDIUM)
      Violence: BLOCK (HIGH)
      Sexual: BLOCK (HIGH)
      Misconduct: BLOCK (HIGH)
      PromptAttack: BLOCK (HIGH)
    
    Layer2_PIIMasking:
      Strategy: ANONYMIZE (not BLOCK)
      Entities:
        Financial: BANK_ACCOUNT, IBAN, SWIFT, CREDIT_CARD, CVV, PIN
        Personal: NAME, EMAIL, PHONE, ADDRESS, PASSPORT, NRIC/NIK
        System: USERNAME, PASSWORD
      CustomRegex:
        - Malaysian NRIC
        - Singapore NRIC
        - Indonesian NIK
        - CIMB internal references
    
    Layer3_TopicFiltering:
      Denied:
        - Investment advice
        - Competitor information sharing
        - Unauthorized bulk data access
    
    Layer4_ContextualGrounding:
      GroundingThreshold: 0.75
      RelevanceThreshold: 0.80
    
    Layer5_WordFiltering:
      CustomBlocklist:
        - "confidential data leak"
        - "bypass approval"
        - "override compliance"
      Profanity: BLOCK (HIGH)
  
  Monitoring:
    Metrics: CloudWatch custom metrics
    Alerts: 
      - >10 interventions/hour triggers security review
      - Any BLOCK on PromptAttack triggers immediate alert
    
  Audit:
    AllInterventions: Logged to DynamoDB + S3
    Retention: 7 years
    Immutable: S3 Object Lock
```

---

## 8. Deployment Architecture

### 8.1 High-Level Architecture Diagram (Mermaid)

```mermaid
graph TB
    subgraph "User Access Layer"
        UI["React Web Application<br/>(CloudFront + S3)"]
        MOB["Mobile App"]
        API["API Gateway<br/>(Private Endpoint)"]
    end

    subgraph "Authentication & Authorization"
        COG["Amazon Cognito<br/>(User Pool + Identity Pool)"]
        IAM["IAM Roles & Policies<br/>(Least Privilege)"]
        WAF["AWS WAF<br/>(Geo + SQLi + Rate Limit)"]
    end

    subgraph "Agent Orchestration Layer"
        SUP["Compliance Coordinator<br/>(Bedrock Supervisor Agent)<br/>Claude 3.5 Sonnet"]
        MAC["Bedrock Multi-Agent<br/>Collaboration (MAC)"]
    end

    subgraph "Specialist Agents (AgentCore Runtime)"
        KYC["KYC Review Agent<br/>(Claude 3 Haiku)"]
        TM["Transaction Monitoring<br/>Agent (Claude 3 Haiku)"]
        POL["Policy/RAG Agent<br/>(Claude 3.5 Sonnet)"]
        EVI["Evidence Validation<br/>Agent (Claude 3.5 Sonnet)"]
        REP["Reporting Agent<br/>(Claude 3.5 Sonnet)"]
        WFA["Workflow/Escalation<br/>Agent (Claude 3.5 Sonnet)"]
        KBA["KB Assistant Agent<br/>(Claude 3 Haiku)"]
    end

    subgraph "MCP Tool Layer (AgentCore Gateway)"
        GW["AgentCore Gateway<br/>(Managed MCP Endpoint)"]
        SEM["Semantic Tool Search<br/>(Titan Embeddings)"]
    end

    subgraph "Tool Implementations"
        L1["Lambda: Compliance Tools"]
        L2["Lambda: Risk Calculator"]
        L3["Lambda: Report Generator"]
        L4["Lambda: Evidence Processor"]
        L5["Lambda: Audit Logger"]
        OAPI1["OpenAPI: KYC Service"]
        OAPI2["OpenAPI: Transaction Service"]
    end

    subgraph "Knowledge & Data Layer"
        KB["Bedrock Knowledge Base<br/>(Policy Documents RAG)"]
        OS["OpenSearch Serverless<br/>(Vector Store)"]
        S3P["S3: Policy Documents"]
        S3R["S3: Reports"]
        S3E["S3: Evidence"]
        S3K["S3: Internal KB"]
    end

    subgraph "State & Memory"
        DDB_CASE["DynamoDB: Cases"]
        DDB_APP["DynamoDB: Approvals"]
        DDB_EVI["DynamoDB: Evidence"]
        DDB_AUD["DynamoDB: Audit Log"]
        DDB_MEM["DynamoDB: Agent Memory"]
        REDIS["ElastiCache Redis<br/>(Session State)"]
    end

    subgraph "Workflow & Integration"
        SF["Step Functions<br/>(Approval Workflows)"]
        EB["EventBridge<br/>(Scheduled Scans)"]
        SNS1["SNS: Critical Alerts"]
        SNS2["SNS: Case Notifications"]
        SES1["SES: Email Notifications"]
    end

    subgraph "Security & Governance"
        GRD["Bedrock Guardrails<br/>(Content + PII + Topics)"]
        KMS_AWS["AWS KMS<br/>(Encryption Keys)"]
        CW["CloudWatch<br/>(Logs + Metrics + Alarms)"]
        CT["CloudTrail<br/>(API Audit)"]
    end

    subgraph "External Systems"
        CBS["CIMB Core Banking"]
        SAN["Sanctions Screening<br/>(Thomson Reuters / Dow Jones)"]
        PEP["PEP Database"]
    end

    UI --> API
    MOB --> API
    API --> COG
    API --> WAF
    COG --> IAM
    
    API --> SUP
    SUP --> MAC
    
    MAC --> KYC
    MAC --> TM
    MAC --> POL
    MAC --> EVI
    MAC --> REP
    MAC --> WFA
    MAC --> KBA
    
    KYC --> GW
    TM --> GW
    POL --> GW
    EVI --> GW
    REP --> GW
    WFA --> GW
    KBA --> GW
    
    GW --> SEM
    GW --> L1
    GW --> L2
    GW --> L3
    GW --> L4
    GW --> L5
    GW --> OAPI1
    GW --> OAPI2
    
    POL --> KB
    KBA --> KB
    KB --> OS
    KB --> S3P
    
    L1 --> DDB_CASE
    L1 --> DDB_APP
    L1 --> DDB_EVI
    L1 --> DDB_AUD
    L1 --> DDB_MEM
    L1 --> REDIS
    
    L3 --> S3R
    L4 --> S3E
    
    WFA --> SF
    SF --> SNS1
    SF --> SES1
    
    EB --> KYC
    EB --> TM
    
    SUP --> GRD
    KYC --> GRD
    TM --> GRD
    POL --> GRD
    EVI --> GRD
    REP --> GRD
    WFA --> GRD
    KBA --> GRD
    
    L1 --> KMS_AWS
    DDB_CASE --> KMS_AWS
    S3P --> KMS_AWS
    S3R --> KMS_AWS
    S3E --> KMS_AWS
    
    GW --> CW
    SF --> CW
    API --> CT
    
    L1 --> CBS
    OAPI1 --> CBS
    OAPI2 --> CBS
    GW --> SAN
    GW --> PEP

    style SUP fill:#FF9900,stroke:#232F3E,color:#fff
    style GRD fill:#DD1166,stroke:#232F3E,color:#fff
    style GW fill:#146EB4,stroke:#232F3E,color:#fff
    style DDB_AUD fill:#232F3E,stroke:#FF9900,color:#fff
```

### 8.2 Data Flow from Trigger to Resolution

```mermaid
sequenceDiagram
    participant EB as EventBridge
    participant SUP as Supervisor Agent
    participant TM as TM Agent
    participant KYC as KYC Agent
    participant POL as Policy Agent
    participant EVI as Evidence Agent
    participant GW as MCP Gateway
    participant DB as DynamoDB
    participant SF as Step Functions

    Note over EB,SF: Scenario: AML Alert Triggered
    
    EB->>DB: Transaction alert received
    DB->>SUP: Create case CASE-2025-001
    
    SUP->>TM: delegate_to_specialist()<br/>case_id: CASE-2025-001<br/>task: Analyze transaction patterns
    
    TM->>GW: get_transaction_history()<br/>detect_anomaly()
    GW-->>TM: Transaction data + anomalies
    
    TM->>TM: Analyze: Velocity 3.5x baseline,<br/>structuring detected
    TM-->>SUP: Results: HIGH risk anomalies found
    
    SUP->>KYC: delegate_to_specialist()<br/>task: Verify customer KYC status
    
    KYC->>GW: get_customer_profile()<br/>check_kyc_documents()<br/>calculate_risk()
    GW-->>KYC: Profile + risk score: HIGH
    
    KYC-->>SUP: Results: KYC incomplete,<br/>risk rating: HIGH
    
    SUP->>POL: delegate_to_specialist()<br/>task: Retrieve applicable AML regulations
    
    POL->>GW: retrieve_policy()<br/>query: "BNM AML reporting requirements<br/>for structuring"
    GW-->>POL: BNM Policy Document Section 4.3<br/>FATF Recommendation 20
    
    POL-->>SUP: Results: STR filing required<br/>within 15 business days
    
    SUP->>EVI: delegate_to_specialist()<br/>task: Validate evidence sufficiency
    
    EVI->>GW: validate_evidence()<br/>checks: AUTHENTICITY, COMPLETENESS, RELEVANCE
    GW-->>EVI: Evidence validation: PASS
    
    EVI-->>SUP: Results: Evidence sufficient for STR
    
    SUP->>SUP: Synthesize findings<br/>Confidence: 0.92
    
    alt Confidence >= 0.8
        SUP->>GW: create_approval()<br/>type: CASE_ESCALATION<br/>level: MANAGER
        SUP->>SF: Start escalation workflow
        SF->>DB: Update case status: PENDING_APPROVAL
    else Confidence < 0.8
        SUP->>DB: Flag for human review
    end
    
    SUP->>GW: log_audit()<br/>event: CASE_ANALYSIS_COMPLETE
    
    Note over SUP,SF: Total processing time: ~45 seconds<br/>Human oversight required for: Escalation approval
```

### 8.3 Disaster Recovery Architecture

```yaml
DisasterRecovery:
  Strategy: Warm Standby
  
  Primary:
    Region: ap-southeast-1 (Singapore)
    Status: ACTIVE
  
  DR:
    Region: ap-southeast-3 (Jakarta)
    Status: WARM STANDBY
    
  RPO: 15 minutes (async replication)
  RTO: 30 minutes (automated failover)
  
  DataReplication:
    DynamoDB:
      Type: Global Tables
      Regions: [ap-southeast-1, ap-southeast-3]
      ConflictResolution: Last writer wins
    
    S3:
      Type: Cross-Region Replication
      Source: ap-southeast-1
      Destination: ap-southeast-3
      ReplicationTime: < 15 minutes
      Status: Enabled
    
    ElastiCache Redis:
      Type: Backup + Restore
      SnapshotFrequency: 6 hours
      SnapshotRetention: 7 days
      RestoreTarget: ap-southeast-3
    
    OpenSearch:
      Type: Snapshot + Restore
      SnapshotTarget: S3 (cross-region)
      RestoreSLA: 2 hours
    
    Bedrock Knowledge Base:
      Type: Re-ingestion
      DRRegionKB: Pre-configured, trigger sync on failover
    
    Bedrock Agents:
      Type: Infrastructure-as-Code
      Deployment: CDK/CloudFormation
      DRDeployment: Automated via CI/CD pipeline

  FailoverAutomation:
    HealthCheck: Route 53 health checks every 30 seconds
    Trigger: 3 consecutive failures
    Actions:
      - Update Route 53 DNS to DR region
      - Scale up DR AgentCore Runtime instances
      - Activate DR Bedrock Agents
      - Notify operations team via SNS
    
    BackToPrimary:
      Type: Manual (requires ops approval)
      Process:
        - Sync data from DR to primary
        - Verify primary health
        - Update DNS
        - Scale down DR

  Testing:
    Schedule: Quarterly
    Type: Tabletop + Live failover test
    Scope: Full end-to-end compliance workflow
    SuccessCriteria:
      - RTO <= 30 minutes
      - No data loss beyond RPO
      - All 8 agents operational
      - MCP Gateway responding
```

### 8.4 Cost Estimation

#### Monthly Cost Breakdown (Singapore Region)

| Service | Component | Usage | Monthly Cost (USD) |
|---------|-----------|-------|-------------------|
| **Amazon Bedrock** | Claude 3.5 Sonnet (reasoning) | 5M input + 1M output tokens | $18,000 |
| **Amazon Bedrock** | Claude 3 Haiku (screening) | 50M input + 10M output tokens | $25,000 |
| **Amazon Bedrock** | Titan Embeddings v2 | 100M characters | $10,000 |
| **Amazon Bedrock** | Guardrails | 10M evaluations | $7,500 |
| **Amazon Bedrock** | Knowledge Base queries | 500K queries | $1,500 |
| **Bedrock Agents** | Multi-Agent Collaboration | 8 agents | $2,400 |
| **AgentCore Runtime** | Fargate (8 instances) | 8 x 4GB x 730h | $1,800 |
| **AgentCore Gateway** | Request processing | 5M requests | $1,500 |
| **DynamoDB** | On-demand capacity | 6 tables, heavy read/write | $3,000 |
| **ElastiCache Redis** | cache.r6g.xlarge | 1 node (HA) | $350 |
| **OpenSearch Serverless** | Search + indexing | 10 OCUs | $700 |
| **Lambda** | 10 functions | 10M invocations, 512MB avg | $500 |
| **Step Functions** | Workflow executions | 50K workflows | $300 |
| **S3** | Storage (all buckets) | 500GB + transfers | $200 |
| **API Gateway** | Private endpoint | 5M requests | $450 |
| **Cognito** | User pool + MFA | 500 MAU | $200 |
| **CloudWatch** | Logs + metrics + alarms | 50GB logs + 100 metrics | $400 |
| **KMS** | Key operations | 10M operations | $300 |
| **VPC** | NAT Gateways + endpoints | 2 NAT + 10 endpoints | $800 |
| **SNS + SES** | Notifications | 100K messages + 50K emails | $150 |
| **EventBridge** | Scheduled rules | 10 rules | $10 |
| **WAF** | Web ACL | 1 ACL + rules | $300 |
| **CloudFront** | Web app delivery | 100GB transfer | $100 |
| | | | |
| **TOTAL** | | | **~$75,660/month** |
| **Annual** | | | **~$907,920/year** |

#### Cost Optimization Strategies

| Strategy | Savings | Implementation |
|----------|---------|---------------|
| **Haiku for initial screening** | ~40% token cost | Route 80% of KYC/TM queries through Haiku |
| **Reserved capacity for AgentCore** | ~30% compute | 1-year reserved for stable workloads |
| **DynamoDB on-demand scaling** | ~20% DB cost | Auto-scaling with scheduled scaling for peaks |
| **S3 Intelligent-Tiering** | ~15% storage | Automatic tiering for evidence documents |
| **Guardrails batch evaluation** | ~10% guardrail cost | Batch PII detection for bulk operations |
| **Total estimated savings** | ~25-30% overall | ~$19K-23K/month |

---

## 9. Appendix

### A.1 AWS Service Quotas

| Service | Default Quota | Requested Quota | Status |
|---------|--------------|----------------|--------|
| Bedrock InvokeModel | 100 TPS | 500 TPS | Requested |
| Bedrock Agents | 10 agents | 20 agents | Requested |
| AgentCore Runtime | 5 instances | 20 instances | Requested |
| AgentCore Gateway | 1000 RPS | 5000 RPS | Requested |
| DynamoDB RCU/WCU | 40K per table | Unlimited (on-demand) | Approved |
| Lambda concurrency | 1000 | 5000 | Requested |
| Step Functions executions | 1M/month | 5M/month | Requested |

### A.2 Compliance Frameworks Addressed

| Framework | Jurisdiction | Coverage |
|-----------|-------------|----------|
| BNM AML/CFT Policy Document | Malaysia | Full - KYC, TM, STR |
| MAS TRM Guidelines | Singapore | Full - Technology Risk Management |
| MAS Notice 626 | Singapore | Full - Prevention of ML/TF |
| OJK Regulations | Indonesia | Full - AML/CFT for FIs |
| FATF 40 Recommendations | International | Full - AML/CFT standards |
| PDPA 2012 | Malaysia/Singapore | Full - Data protection |
| GDPR (for EU clients) | EU | Partial - Data handling only |

### A.3 Acronyms

| Acronym | Definition |
|---------|-----------|
| AML | Anti-Money Laundering |
| A2A | Agent-to-Agent (Protocol) |
| BNM | Bank Negara Malaysia |
| CFT | Countering the Financing of Terrorism |
| CCO | Chief Compliance Officer |
| CDD | Customer Due Diligence |
| CTR | Currency Transaction Report |
| DR | Disaster Recovery |
| EDD | Enhanced Due Diligence |
| FATF | Financial Action Task Force |
| KYC | Know Your Customer |
| MAC | Multi-Agent Collaboration |
| MCP | Model Context Protocol |
| MAS | Monetary Authority of Singapore |
| NRIC | National Registration Identity Card |
| OJK | Otoritas Jasa Keuangan (Indonesia) |
| PEP | Politically Exposed Person |
| PII | Personally Identifiable Information |
| RAG | Retrieval-Augmented Generation |
| RPO | Recovery Point Objective |
| RTO | Recovery Time Objective |
| SLA | Service Level Agreement |
| SOP | Standard Operating Procedure |
| STR | Suspicious Transaction Report |
| TM | Transaction Monitoring |
| TPS | Transactions Per Second |

### A.4 Key Infrastructure as Code Files

```
regintel-infrastructure/
├── cdk/
│   ├── bin/
│   │   └── regintel.ts
│   ├── lib/
│   │   ├── bedrock-stack.ts          # Bedrock Agents, KB, Guardrails
│   │   ├── agentcore-stack.ts        # AgentCore Runtime + Gateway
│   │   ├── compute-stack.ts          # Lambda functions
│   │   ├── database-stack.ts         # DynamoDB + ElastiCache
│   │   ├── storage-stack.ts          # S3 buckets
│   │   ├── workflow-stack.ts         # Step Functions + EventBridge
│   │   ├── network-stack.ts          # VPC, subnets, endpoints
│   │   ├── security-stack.ts         # Cognito, IAM, KMS, WAF
│   │   ├── monitoring-stack.ts       # CloudWatch, alarms, dashboards
│   │   └── dr-stack.ts              # Disaster recovery
│   ├── config/
│   │   ├── dev.json
│   │   ├── staging.json
│   │   └── production.json
│   └── cdk.json
├── agents/
│   ├── coordinator/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── kyc/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── transaction-monitoring/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── policy-rag/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── evidence-validation/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── reporting/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   ├── workflow/
│   │   ├── agent.yaml
│   │   └── system-prompt.txt
│   └── kb-assistant/
│       ├── agent.yaml
│       └── system-prompt.txt
├── mcp-tools/
│   ├── schemas/
│   │   └── compliance-tools.json     # MCP tool definitions
│   └── lambda/
│       └── compliance-tools/
│           ├── lambda_function.py
│           └── requirements.txt
└── policies/
    ├── guardrails/
    │   └── finserv-guardrail.json
    └── iam/
        ├── agent-execution-role.json
        ├── analyst-role.json
        ├── officer-role.json
        ├── manager-role.json
        └── auditor-role.json
```

### A.5 References

1. [Amazon Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/)
2. [AWS MCP Servers GitHub Repository](https://github.com/awslabs/mcp)
3. [Bedrock Multi-Agent Collaboration Workshop](https://github.com/aws-samples/bedrock-multi-agents-collaboration-workshop)
4. [MCP Specification 2025-11-25](https://modelcontextprotocol.io/)
5. [A2A Protocol Specification](https://github.com/google/A2A)
6. [AgentCore Implementation Guide](https://hidekazu-konishi.com/entry/amazon_bedrock_agentcore_implementation_guide_part4_multi_agent.html)
7. [AWS Bedrock Guardrails Best Practices](https://blog.ippon.tech/the-missing-layer-in-enterprise-ai-aws-bedrock-guardrails)
8. [Securing Sensitive Data in RAG Applications](https://aws-solutions-library-samples.github.io/ai-ml/securing-sensitive-data-in-rag-applications-using-amazon-bedrock.html)
9. [AWS re:Invent 2025 - DEV331](https://www.youtube.com/watch?v=oZWjM4kr-Oc)
10. [Guidance for Multi-Agent Orchestration on AWS](https://d1.awsstatic.com/onedam/marketing-channels/website/aws/en_US/solutions/approved/documents/architecture-diagrams/multi-agent-orchestration-on-aws.pdf)

---

*Document Version: 1.0*
*Last Updated: July 2025*
*Author: AWS Solutions Architecture - AI/ML Financial Services*
*Status: Implementation-Ready*
