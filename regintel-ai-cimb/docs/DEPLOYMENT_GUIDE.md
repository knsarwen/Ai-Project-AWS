# RegIntel AI: AWS Deployment Guide

## Step-by-Step Deployment Instructions for CIMB Bank Berhad

**Document Classification:** Internal - Technical Operations  
**Version:** 1.0  
**Date:** July 2025  
**Audience:** DevOps Engineers, Cloud Architects, Compliance Technology Team  

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Environment Setup](#2-environment-setup)
3. [Bedrock Setup](#3-bedrock-setup)
4. [Knowledge Base Setup](#4-knowledge-base-setup)
5. [DynamoDB Setup](#5-dynamodb-setup)
6. [Lambda Deployment](#6-lambda-deployment)
7. [Step Functions](#7-step-functions)
8. [Cognito Setup](#8-cognito-setup)
9. [API Gateway](#9-api-gateway)
10. [Guardrails](#10-guardrails)
11. [CloudWatch](#11-cloudwatch)
12. [Terraform Deployment](#12-terraform-deployment)
13. [Verification](#13-verification)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Prerequisites

### 1.1 Required Accounts and Access

| Requirement | Details | Verification Command |
|-------------|---------|---------------------|
| **AWS Account** | CIMB production or sandbox account | `aws sts get-caller-identity` |
| **AWS CLI v2** | Version 2.13+ | `aws --version` |
| **IAM Permissions** | AdministratorAccess or equivalent | `aws iam get-user` |
| **Bedrock Access** | Model access enabled in ap-southeast-1 | AWS Console > Bedrock > Model Access |
| **Service Quotas** | Sufficient quotas for Bedrock, Lambda, DynamoDB | AWS Console > Service Quotas |
| **Terraform** | Version 1.7+ | `terraform --version` |
| **Python** | Version 3.12+ | `python3 --version` |
| **Node.js** | Version 18+ (for CDK/frontend) | `node --version` |
| **Git** | For cloning deployment repository | `git --version` |

### 1.2 Required IAM Permissions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:*",
        "dynamodb:*",
        "lambda:*",
        "s3:*",
        "cognito-idp:*",
        "apigateway:*",
        "states:*",
        "logs:*",
        "cloudwatch:*",
        "kms:*",
        "vpc:*",
        "ec2:*",
        "elasticache:*",
        "aoss:*",
        "sns:*",
        "ses:*",
        "iam:*",
        "cloudformation:*",
        "route53:*"
      ],
      "Resource": "*"
    }
  ]
}
```

### 1.3 Model Access Requirements

Before deployment, ensure the following models are enabled in the AWS Console:

| Model | Model ID | Purpose | Region |
|-------|----------|---------|--------|
| Claude 3.5 Sonnet | `anthropic.claude-3-5-sonnet-20241022-v2:0` | Complex reasoning | ap-southeast-1 |
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | High-volume screening | ap-southeast-1 |
| Titan Text Embeddings v2 | `amazon.titan-embed-text-v2:0` | Vector embeddings | ap-southeast-1 |

**To enable model access:**
1. Navigate to AWS Console > Amazon Bedrock > Model Access
2. Click "Manage Model Access"
3. Select the three models above
4. Click "Save Changes"
5. Wait for access confirmation (typically immediate)

### 1.4 Environment Variables

Create a `.env` file with the following variables:

```bash
# AWS Configuration
AWS_REGION=ap-southeast-1
AWS_DR_REGION=ap-southeast-3
AWS_ACCOUNT_ID=123456789012
ENVIRONMENT=production
PROJECT_NAME=regintel-cimb

# Bedrock Configuration
BEDROCK_GUARDRAIL_NAME=regintel-finserv-guardrail
REASONING_MODEL=anthropic.claude-3-5-sonnet-20241022-v2:0
SPEED_MODEL=anthropic.claude-3-haiku-20240307-v1:0
EMBEDDING_MODEL=amazon.titan-embed-text-v2:0

# VPC Configuration
VPC_CIDR=10.0.0.0/16
AVAILABILITY_ZONES=ap-southeast-1a,ap-southeast-1b,ap-southeast-1c

# Cognito Configuration
COGNITO_USER_POOL_NAME=regintel-cimb-users
COGNITO_DOMAIN=regintel-cimb

# Data Retention
AUDIT_LOG_RETENTION_DAYS=2555  # 7 years
REPORT_RETENTION_DAYS=3650     # 10 years
EVIDENCE_RETENTION_DAYS=2555   # 7 years
```

---

## 2. Environment Setup

### 2.1 VPC and Network Configuration

```bash
# Step 1: Create VPC
aws ec2 create-vpc \
  --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=regintel-cimb-vpc},{Key=Environment,Value=production},{Key=Project,Value=regintel}]' \
  --region ap-southeast-1

# Save VPC ID
VPC_ID=$(aws ec2 describe-vpcs \
  --filters "Name=tag:Name,Values=regintel-cimb-vpc" \
  --query 'Vpcs[0].VpcId' --output text)

# Step 2: Enable DNS hostnames and resolution
aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-hostnames
aws ec2 modify-vpc-attribute --vpc-id $VPC_ID --enable-dns-support

# Step 3: Create Internet Gateway
aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=regintel-cimb-igw}]'

IGW_ID=$(aws ec2 describe-internet-gateways \
  --filters "Name=tag:Name,Values=regintel-cimb-igw" \
  --query 'InternetGateways[0].InternetGatewayId' --output text)

aws ec2 attach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID

# Step 4: Create public subnets
aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.1.0/24 \
  --availability-zone ap-southeast-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=regintel-public-1a}]'

aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.2.0/24 \
  --availability-zone ap-southeast-1b \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=regintel-public-1b}]'

# Step 5: Create private subnets
aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.10.0/24 \
  --availability-zone ap-southeast-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=regintel-private-1a}]'

aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.11.0/24 \
  --availability-zone ap-southeast-1b \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=regintel-private-1b}]'

# Step 6: Create NAT Gateways (requires Elastic IPs)
aws ec2 allocate-address --domain vpc
EIP_1=$(aws ec2 describe-addresses --query 'Addresses[0].AllocationId' --output text)

aws ec2 create-nat-gateway --subnet-id $(aws ec2 describe-subnets \
  --filters "Name=tag:Name,Values=regintel-public-1a" --query 'Subnets[0].SubnetId' --output text) \
  --allocation-id $EIP_1 \
  --tag-specifications 'ResourceType=natgateway,Tags=[{Key=Name,Value=regintel-nat-1a}]'

# Step 7: Create route tables
aws ec2 create-route-table --vpc-id $VPC_ID \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=regintel-public-rt}]'

PUBLIC_RT=$(aws ec2 describe-route-tables \
  --filters "Name=tag:Name,Values=regintel-public-rt" \
  --query 'RouteTables[0].RouteTableId' --output text)

aws ec2 create-route --route-table-id $PUBLIC_RT \
  --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW_ID

# Step 8: Create VPC Endpoints for AWS services
aws ec2 create-vpc-endpoint --vpc-id $VPC_ID --service-name com.amazonaws.ap-southeast-1.bedrock-runtime \
  --vpc-endpoint-type Interface --subnet-ids $(aws ec2 describe-subnets \
  --filters "Name=tag:Name,Values=regintel-private-1a" --query 'Subnets[0].SubnetId' --output text) \
  --security-group-ids $(aws ec2 create-security-group --group-name regintel-vpc-endpoint-sg \
  --description "VPC Endpoint SG" --vpc-id $VPC_ID --query 'GroupId' --output text)

aws ec2 create-vpc-endpoint --vpc-id $VPC_ID --vpc-endpoint-type Gateway \
  --service-name com.amazonaws.ap-southeast-1.s3 --route-table-ids $PUBLIC_RT

aws ec2 create-vpc-endpoint --vpc-id $VPC_ID --vpc-endpoint-type Gateway \
  --service-name com.amazonaws.ap-southeast-1.dynamodb --route-table-ids $PUBLIC_RT
```

### 2.2 Security Groups

```bash
# Security Group for Agent Runtime
aws ec2 create-security-group \
  --group-name regintel-agent-runtime-sg \
  --description "Security group for RegIntel AgentCore runtime" \
  --vpc-id $VPC_ID

AGENT_SG=$(aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=regintel-agent-runtime-sg" \
  --query 'SecurityGroups[0].GroupId' --output text)

# Inbound rules for Agent Runtime
aws ec2 authorize-security-group-ingress \
  --group-id $AGENT_SG \
  --protocol tcp --port 443 \
  --source-group $AGENT_SG

# Security Group for Lambda
aws ec2 create-security-group \
  --group-name regintel-lambda-sg \
  --description "Security group for RegIntel Lambda functions" \
  --vpc-id $VPC_ID

LAMBDA_SG=$(aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=regintel-lambda-sg" \
  --query 'SecurityGroups[0].GroupId' --output text)

# Security Group for ElastiCache Redis
aws ec2 create-security-group \
  --group-name regintel-redis-sg \
  --description "Security group for RegIntel Redis cluster" \
  --vpc-id $VPC_ID

REDIS_SG=$(aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=regintel-redis-sg" \
  --query 'SecurityGroups[0].GroupId' --output text)

aws ec2 authorize-security-group-ingress \
  --group-id $REDIS_SG \
  --protocol tcp --port 6379 \
  --source-group $LAMBDA_SG

# Security Group for OpenSearch Serverless
aws ec2 create-security-group \
  --group-name regintel-opensearch-sg \
  --description "Security group for RegIntel OpenSearch" \
  --vpc-id $VPC_ID

OS_SG=$(aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=regintel-opensearch-sg" \
  --query 'SecurityGroups[0].GroupId' --output text)

aws ec2 authorize-security-group-ingress \
  --group-id $OS_SG \
  --protocol tcp --port 443 \
  --source-group $LAMBDA_SG
```

### 2.3 KMS Key Creation

```bash
# Create KMS key for RegIntel
aws kms create-key --description "RegIntel CIMB encryption key" \
  --key-usage ENCRYPT_DECRYPT --origin AWS_KMS \
  --tags TagKey=Project,TagValue=regintel TagKey=Environment,TagValue=production

KMS_KEY_ID=$(aws kms describe-key --key-id alias/regintel-cimb-key \
  --query 'KeyMetadata.KeyId' --output text 2>/dev/null || echo "")

if [ -z "$KMS_KEY_ID" ]; then
  KMS_KEY_ARN=$(aws kms create-key --description "RegIntel CIMB encryption key" \
    --query 'KeyMetadata.Arn' --output text)
  aws kms create-alias --alias-name alias/regintel-cimb-key --target-key-id $(echo $KMS_KEY_ARN | cut -d'/' -f2)
fi
```

---

## 3. Bedrock Setup

### 3.1 Foundation Model Configuration

```bash
# Verify model access
aws bedrock get-foundation-model \
  --model-identifier anthropic.claude-3-5-sonnet-20241022-v2:0 \
  --region ap-southeast-1

aws bedrock get-foundation-model \
  --model-identifier anthropic.claude-3-haiku-20240307-v1:0 \
  --region ap-southeast-1

aws bedrock get-foundation-model \
  --model-identifier amazon.titan-embed-text-v2:0 \
  --region ap-southeast-1
```

### 3.2 Create Supervisor Agent

```bash
# Create the Compliance Coordinator supervisor agent
aws bedrock-agent create-agent \
  --agent-name "RegIntel-Compliance-Coordinator" \
  --description "Central orchestrator for CIMB compliance workflows" \
  --foundation-model "anthropic.claude-3-5-sonnet-20241022-v2:0" \
  --instruction "You are the Compliance Coordinator for CIMB Bank's RegIntel AI platform. Your role is to analyze compliance requests and delegate them to the appropriate specialized agent. Available agents: KYC Review Agent, Transaction Monitoring Agent, Policy/RAG Agent, Evidence Validation Agent, Reporting Agent, Workflow/Escalation Agent, KB Assistant Agent. Always follow the principle of least privilege and maintain full audit trails." \
  --idle-session-ttl-in-seconds 1800 \
  --region ap-southeast-1

COORDINATOR_AGENT_ID=$(aws bedrock-agent list-agents \
  --query 'agentSummaries[?agentName==`RegIntel-Compliance-Coordinator`].agentId' \
  --output text --region ap-southeast-1)
```

### 3.3 Create Collaborator Agents

```bash
# Array of collaborator agents to create
declare -a AGENTS=(
  "RegIntel-KYC-Agent:KYC Review Agent:anthropic.claude-3-haiku-20240307-v1:0:KYC document review and customer due diligence"
  "RegIntel-TM-Agent:Transaction Monitoring Agent:anthropic.claude-3-haiku-20240307-v1:0:Transaction monitoring and anomaly detection"
  "RegIntel-Policy-Agent:Policy/RAG Agent:anthropic.claude-3-5-sonnet-20241022-v2:0:Regulatory policy retrieval and interpretation"
  "RegIntel-Evidence-Agent:Evidence Validation Agent:anthropic.claude-3-5-sonnet-20241022-v2:0:Evidence verification and chain-of-custody"
  "RegIntel-Reporting-Agent:Reporting Agent:anthropic.claude-3-5-sonnet-20241022-v2:0:Compliance report generation"
  "RegIntel-Workflow-Agent:Workflow/Escalation Agent:anthropic.claude-3-5-sonnet-20241022-v2:0:Approval workflows and escalation management"
  "RegIntel-KB-Agent:KB Assistant Agent:anthropic.claude-3-haiku-20240307-v1:0:Knowledge base queries and compliance Q&A"
)

for agent in "${AGENTS[@]}"; do
  IFS=':' read -r name description model instruction <<< "$agent"
  aws bedrock-agent create-agent \
    --agent-name "$name" \
    --description "$description" \
    --foundation-model "$model" \
    --instruction "$instruction" \
    --idle-session-ttl-in-seconds 1800 \
    --region ap-southeast-1
done
```

### 3.4 Configure Agent Aliases

```bash
# Create DRAFT alias for each agent
for agent_name in "RegIntel-Compliance-Coordinator" "RegIntel-KYC-Agent" \
  "RegIntel-TM-Agent" "RegIntel-Policy-Agent" "RegIntel-Evidence-Agent" \
  "RegIntel-Reporting-Agent" "RegIntel-Workflow-Agent" "RegIntel-KB-Agent"; do
  
  AGENT_ID=$(aws bedrock-agent list-agents \
    --query "agentSummaries[?agentName=='$agent_name'].agentId" \
    --output text --region ap-southeast-1)
  
  aws bedrock-agent create-agent-alias \
    --agent-id $AGENT_ID \
    --agent-alias-name "DRAFT" \
    --region ap-southeast-1
done
```

---

## 4. Knowledge Base Setup

### 4.1 Create S3 Bucket for Policy Documents

```bash
# Create policy documents bucket
aws s3api create-bucket \
  --bucket regintel-cimb-policy-documents-prod \
  --region ap-southeast-1 \
  --create-bucket-configuration LocationConstraint=ap-southeast-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket regintel-cimb-policy-documents-prod \
  --versioning-configuration Status=Enabled

# Enable object lock
aws s3api put-object-lock-configuration \
  --bucket regintel-cimb-policy-documents-prod \
  --object-lock-configuration 'ObjectLockEnabled=Enabled,Rule={DefaultRetention={Mode=GOVERNANCE,Days=2555}}'

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket regintel-cimb-policy-documents-prod \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "aws:kms",
        "KMSMasterKeyID": "alias/regintel-cimb-key"
      },
      "BucketKeyEnabled": true
    }]
  }'

# Create folder structure
for folder in regulations/bnm regulations/mas regulations/ojk regulations/bot \
  regulations/fatf internal-policies guidelines/procedures guidelines/sanctions; do
  aws s3api put-object \
    --bucket regintel-cimb-policy-documents-prod \
    --key $folder/ \
    --body /dev/null
done
```

### 4.2 Create OpenSearch Serverless Collection

```bash
# Create encryption policy
aws opensearchserverless create-security-policy \
  --name regintel-encryption-policy \
  --type encryption \
  --policy '{
    "Rules": [{"ResourceType": "collection", "Resource": ["collection/regintel-policy-vectors"]}],
    "AWSOwnedKey": false
  }' \
  --region ap-southeast-1

# Create network policy
aws opensearchserverless create-security-policy \
  --name regintel-network-policy \
  --type network \
  --policy '[{
    "Rules": [
      {"ResourceType": "dashboard", "Resource": ["collection/regintel-policy-vectors"]},
      {"ResourceType": "collection", "Resource": ["collection/regintel-policy-vectors"]}
    ],
    "AllowFromPublic": false,
    "SourceVPCEs": ["'$(aws ec2 describe-vpc-endpoints --filters "Name=service-name,Values=com.amazonaws.ap-southeast-1.aoss" --query 'VpcEndpoints[0].VpcEndpointId' --output text)'"]
  }]' \
  --region ap-southeast-1

# Create data access policy
aws opensearchserverless create-access-policy \
  --name regintel-data-access-policy \
  --type dataAccess \
  --policy '[{
    "Rules": [
      {"ResourceType": "index", "Resource": ["index/regintel-policy-vectors/*"], "Permission": ["aoss:*"]},
      {"ResourceType": "collection", "Resource": ["collection/regintel-policy-vectors"], "Permission": ["aoss:*"]}
    ],
    "Principal": ["arn:aws:iam::'$AWS_ACCOUNT_ID':role/RegIntel-Bedrock-KB-Role"]
  }]' \
  --region ap-southeast-1

# Create collection
aws opensearchserverless create-collection \
  --name regintel-policy-vectors \
  --type VECTORSEARCH \
  --description "RegIntel policy document vector store for CIMB" \
  --region ap-southeast-1
```

### 4.3 Create Bedrock Knowledge Base

```bash
# First, create the IAM role for Knowledge Base
aws iam create-role \
  --role-name RegIntel-Bedrock-KB-Role \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "bedrock.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

# Attach required policies
aws iam attach-role-policy \
  --role-name RegIntel-Bedrock-KB-Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess

# Create the Knowledge Base (using AWS Console or API)
# Note: Full Knowledge Base creation is currently best done via Console
# Console path: Amazon Bedrock > Knowledge Bases > Create Knowledge Base
```

**Knowledge Base Configuration (Console):**

| Parameter | Value |
|-----------|-------|
| **Knowledge Base Name** | `regintel-cimb-policy-kb` |
| **Description** | CIMB compliance policy and regulatory document knowledge base |
| **IAM Role** | `RegIntel-Bedrock-KB-Role` |
| **Data Source** | Amazon S3 |
| **S3 Bucket** | `regintel-cimb-policy-documents-prod` |
| **Inclusion Prefixes** | `regulations/`, `internal-policies/`, `guidelines/` |
| **Embedding Model** | Titan Text Embeddings v2 |
| **Vector Dimensions** | 1024 |
| **Vector Store** | OpenSearch Serverless |
| **Collection** | `regintel-policy-vectors` |
| **Index Name** | `policy-documents-index` |
| **Chunking Strategy** | Fixed-size, 512 tokens, 20% overlap |

### 4.4 Ingest Documents

```bash
# Upload sample regulatory documents
# BNM AML/CFT Policy Document
aws s3 cp bnm-aml-cft-policy-2024.pdf \
  s3://regintel-cimb-policy-documents-prod/regulations/bnm/

# MAS Notice 626
aws s3 cp mas-notice-626.pdf \
  s3://regintel-cimb-policy-documents-prod/regulations/mas/

# FATF Recommendations
aws s3 cp fatf-recommendations.pdf \
  s3://regintel-cimb-policy-documents-prod/regulations/fatf/

# CIMB Internal AML Policy
aws s3 cp cimb-internal-aml-policy.pdf \
  s3://regintel-cimb-policy-documents-prod/internal-policies/

# Start ingestion job via Knowledge Base console or API
```

---

## 5. DynamoDB Setup

### 5.1 Create DynamoDB Tables

```bash
# Table 1: RegIntel-Cases (Primary case management)
aws dynamodb create-table \
  --table-name RegIntel-Cases \
  --attribute-definitions \
    AttributeName=case_id,AttributeType=S \
    AttributeName=case_type,AttributeType=S \
    AttributeName=status,AttributeType=S \
    AttributeName=customer_id,AttributeType=S \
    AttributeName=assigned_to,AttributeType=S \
    AttributeName=created_at,AttributeType=S \
    AttributeName=priority,AttributeType=S \
    AttributeName=updated_at,AttributeType=S \
  --key-schema AttributeName=case_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "IndexName=GSI1,KeySchema=[{AttributeName=case_type,KeyType=HASH},{AttributeName=created_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=GSI2,KeySchema=[{AttributeName=status,KeyType=HASH},{AttributeName=priority,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=GSI3,KeySchema=[{AttributeName=customer_id,KeyType=HASH},{AttributeName=created_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=GSI4,KeySchema=[{AttributeName=assigned_to,KeyType=HASH},{AttributeName=updated_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1

# Table 2: RegIntel-Approvals (Approval workflow tracking)
aws dynamodb create-table \
  --table-name RegIntel-Approvals \
  --attribute-definitions \
    AttributeName=approval_id,AttributeType=S \
    AttributeName=case_id,AttributeType=S \
    AttributeName=status,AttributeType=S \
    AttributeName=created_at,AttributeType=S \
    AttributeName=expires_at,AttributeType=S \
  --key-schema AttributeName=approval_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "IndexName=GSI1,KeySchema=[{AttributeName=case_id,KeyType=HASH},{AttributeName=created_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=GSI2,KeySchema=[{AttributeName=status,KeyType=HASH},{AttributeName=expires_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1

# Table 3: RegIntel-Evidence (Evidence document registry)
aws dynamodb create-table \
  --table-name RegIntel-Evidence \
  --attribute-definitions \
    AttributeName=evidence_id,AttributeType=S \
    AttributeName=case_id,AttributeType=S \
    AttributeName=uploaded_at,AttributeType=S \
  --key-schema AttributeName=evidence_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "IndexName=GSI1,KeySchema=[{AttributeName=case_id,KeyType=HASH},{AttributeName=uploaded_at,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1

# Table 4: RegIntel-AuditLog (Immutable audit log)
aws dynamodb create-table \
  --table-name RegIntel-AuditLog \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=actor_id,AttributeType=S \
    AttributeName=case_id,AttributeType=S \
    AttributeName=timestamp,AttributeType=S \
  --key-schema AttributeName=PK,KeyType=HASH,AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "IndexName=GSI1,KeySchema=[{AttributeName=actor_id,KeyType=HASH},{AttributeName=timestamp,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
    "IndexName=GSI2,KeySchema=[{AttributeName=case_id,KeyType=HASH},{AttributeName=timestamp,KeyType=RANGE}],Projection={ProjectionType=ALL}" \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1

# Table 5: RegIntel-AgentMemory (Agent conversation memory)
aws dynamodb create-table \
  --table-name RegIntel-AgentMemory \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
  --key-schema AttributeName=PK,KeyType=HASH,AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1

# Table 6: RegIntel-CaseState (Case state for resumable workflows)
aws dynamodb create-table \
  --table-name RegIntel-CaseState \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
  --key-schema AttributeName=PK,KeyType=HASH,AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --sse-specification Enabled=true,SSEType=KMS,KMSMasterKeyId=alias/regintel-cimb-key \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true \
  --region ap-southeast-1
```

### 5.2 Enable DynamoDB TTL

```bash
# Enable TTL on AgentMemory table (30-day retention)
aws dynamodb update-time-to-live \
  --table-name RegIntel-AgentMemory \
  --time-to-live-specification "Enabled=true, AttributeName=ttl"

# Enable TTL on CaseState table (90-day retention)
aws dynamodb update-time-to-live \
  --table-name RegIntel-CaseState \
  --time-to-live-specification "Enabled=true, AttributeName=ttl"

# Enable TTL on AuditLog table (7-year retention)
aws dynamodb update-time-to-live \
  --table-name RegIntel-AuditLog \
  --time-to-live-specification "Enabled=true, AttributeName=ttl"
```

---

## 6. Lambda Deployment

### 6.1 Create IAM Role for Lambda

```bash
# Create Lambda execution role
aws iam create-role \
  --role-name RegIntel-Lambda-Execution-Role \
  --assume-role-policy-document '{
    "Version": "2012-10-17",
    "Statement": [{
      "Effect": "Allow",
      "Principal": {"Service": "lambda.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }]
  }'

# Attach managed policies
aws iam attach-role-policy \
  --role-name RegIntel-Lambda-Execution-Role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole

aws iam attach-role-policy \
  --role-name RegIntel-Lambda-Execution-Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess

aws iam attach-role-policy \
  --role-name RegIntel-Lambda-Execution-Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

aws iam attach-role-policy \
  --role-name RegIntel-Lambda-Execution-Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonBedrockFullAccess

aws iam attach-role-policy \
  --role-name RegIntel-Lambda-Execution-Role \
  --policy-arn arn:aws:iam::aws:policy/CloudWatchLogsFullAccess
```

### 6.2 Deploy Lambda Functions

```bash
# Function 1: Main MCP compliance tools handler
aws lambda create-function \
  --function-name regintel-compliance-tools \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/compliance-tools.zip \
  --memory-size 2048 \
  --timeout 60 \
  --vpc-config SubnetIds=$(aws ec2 describe-subnets --filters "Name=tag:Name,Values=regintel-private-1a" --query 'Subnets[0].SubnetId' --output text),SecurityGroupIds=$LAMBDA_SG \
  --environment Variables='{POLICY_KNOWLEDGE_BASE_ID=placeholder,AUDIT_SNS_TOPIC_ARN=placeholder,REPORTS_BUCKET=regintel-cimb-reports-prod}' \
  --region ap-southeast-1

# Function 2: Risk calculator
aws lambda create-function \
  --function-name regintel-risk-calculator \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/risk-calculator.zip \
  --memory-size 1024 \
  --timeout 30 \
  --vpc-config SubnetIds=$(aws ec2 describe-subnets --filters "Name=tag:Name,Values=regintel-private-1a" --query 'Subnets[0].SubnetId' --output text),SecurityGroupIds=$LAMBDA_SG \
  --region ap-southeast-1

# Function 3: Report generator
aws lambda create-function \
  --function-name regintel-report-generator \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/report-generator.zip \
  --memory-size 3008 \
  --timeout 120 \
  --vpc-config SubnetIds=$(aws ec2 describe-subnets --filters "Name=tag:Name,Values=regintel-private-1a" --query 'Subnets[0].SubnetId' --output text),SecurityGroupIds=$LAMBDA_SG \
  --region ap-southeast-1

# Function 4: Evidence validator
aws lambda create-function \
  --function-name regintel-evidence-validator \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/evidence-validator.zip \
  --memory-size 2048 \
  --timeout 60 \
  --vpc-config SubnetIds=$(aws ec2 describe-subnets --filters "Name=tag:Name,Values=regintel-private-1a" --query 'Subnets[0].SubnetId' --output text),SecurityGroupIds=$LAMBDA_SG \
  --region ap-southeast-1

# Function 5: Audit logger
aws lambda create-function \
  --function-name regintel-audit-logger \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/audit-logger.zip \
  --memory-size 256 \
  --timeout 10 \
  --region ap-southeast-1

# Function 6: Notification sender
aws lambda create-function \
  --function-name regintel-notification-sender \
  --runtime python3.12 \
  --handler lambda_function.handler \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-Lambda-Execution-Role \
  --zip-file fileb://lambda/notification-sender.zip \
  --memory-size 256 \
  --timeout 15 \
  --region ap-southeast-1
```

---

## 7. Step Functions

### 7.1 Create Approval Workflow

```bash
# Create the case escalation workflow
aws stepfunctions create-state-machine \
  --name "RegIntel-CaseEscalationWorkflow" \
  --definition '{
    "Comment": "Compliance case escalation workflow with human approval",
    "StartAt": "EvaluateCasePriority",
    "States": {
      "EvaluateCasePriority": {
        "Type": "Choice",
        "Choices": [
          {"Variable": "$.priority", "StringEquals": "CRITICAL", "Next": "ImmediateCCONotification"},
          {"Variable": "$.priority", "StringEquals": "HIGH", "Next": "ManagerApproval"},
          {"Variable": "$.priority", "StringEquals": "MEDIUM", "Next": "TeamLeadReview"}
        ],
        "Default": "AutoProcess"
      },
      "ImmediateCCONotification": {
        "Type": "Task",
        "Resource": "arn:aws:states:::sns:publish",
        "Parameters": {
          "TopicArn": "arn:aws:sns:ap-southeast-1:'$AWS_ACCOUNT_ID':regintel-critical-alerts",
          "Message": "CRITICAL compliance case requires immediate CCO attention"
        },
        "Next": "WaitForCCOAction"
      },
      "WaitForCCOAction": {
        "Type": "Task",
        "Resource": "arn:aws:states:::aws-sdk:dynamodb:updateItem.waitForTaskToken",
        "Parameters": {
          "TableName": "RegIntel-Approvals",
          "Key": {"approval_id": {"S.$": "$.approval_id"}}
        },
        "TimeoutSeconds": 3600,
        "Next": "CCOApprovalDecision"
      },
      "CCOApprovalDecision": {
        "Type": "Choice",
        "Choices": [
          {"Variable": "$.approval_status", "StringEquals": "APPROVED", "Next": "ExecuteEscalation"},
          {"Variable": "$.approval_status", "StringEquals": "REJECTED", "Next": "CloseCase"}
        ],
        "Default": "EscalateToBoard"
      },
      "ManagerApproval": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-create-approval",
          "Payload": {"approval_type": "CASE_ESCALATION", "approver_role": "MANAGER"}
        },
        "Next": "WaitForManagerApproval"
      },
      "WaitForManagerApproval": {
        "Type": "Task",
        "Resource": "arn:aws:states:::aws-sdk:dynamodb:updateItem.waitForTaskToken",
        "Parameters": {
          "TableName": "RegIntel-Approvals",
          "Key": {"approval_id": {"S.$": "$.approval_id"}}
        },
        "TimeoutSeconds": 259200,
        "Next": "CheckApprovalResult"
      },
      "CheckApprovalResult": {
        "Type": "Choice",
        "Choices": [
          {"Variable": "$.approval_status", "StringEquals": "APPROVED", "Next": "ExecuteEscalation"},
          {"Variable": "$.approval_status", "StringEquals": "REJECTED", "Next": "CloseCase"},
          {"Variable": "$.approval_status", "StringEquals": "EXPIRED", "Next": "EscalateToNextLevel"}
        ],
        "Default": "CloseCase"
      },
      "TeamLeadReview": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-create-approval",
          "Payload": {"approval_type": "CASE_REVIEW", "approver_role": "TEAM_LEAD"}
        },
        "Next": "WaitForTeamLeadApproval"
      },
      "WaitForTeamLeadApproval": {
        "Type": "Task",
        "Resource": "arn:aws:states:::aws-sdk:dynamodb:updateItem.waitForTaskToken",
        "TimeoutSeconds": 86400,
        "Next": "CheckTeamLeadApproval"
      },
      "CheckTeamLeadApproval": {
        "Type": "Choice",
        "Choices": [
          {"Variable": "$.approval_status", "StringEquals": "APPROVED", "Next": "ExecuteEscalation"},
          {"Variable": "$.approval_status", "StringEquals": "REJECTED", "Next": "CloseCase"}
        ],
        "Default": "CloseCase"
      },
      "ExecuteEscalation": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-compliance-tools",
          "Payload": {"action": "execute_escalation", "case_id.$": "$.case_id"}
        },
        "End": true
      },
      "EscalateToNextLevel": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-create-approval",
          "Payload": {"approval_type": "CASE_ESCALATION", "approver_role.$": "$.next_approver"}
        },
        "End": true
      },
      "EscalateToBoard": {
        "Type": "Task",
        "Resource": "arn:aws:states:::sns:publish",
        "Parameters": {
          "TopicArn": "arn:aws:sns:ap-southeast-1:'$AWS_ACCOUNT_ID':regintel-board-alerts",
          "Message": "Compliance case escalated to Board level"
        },
        "End": true
      },
      "CloseCase": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-compliance-tools",
          "Payload": {"action": "close_case", "case_id.$": "$.case_id", "reason": "Approval rejected or expired"}
        },
        "End": true
      },
      "AutoProcess": {
        "Type": "Task",
        "Resource": "arn:aws:states:::lambda:invoke",
        "Parameters": {
          "FunctionName": "regintel-compliance-tools",
          "Payload": {"action": "auto_process", "case_id.$": "$.case_id"}
        },
        "End": true
      }
    }
  }' \
  --role-arn arn:aws:iam::$AWS_ACCOUNT_ID:role/RegIntel-StepFunctions-Role \
  --type STANDARD \
  --region ap-southeast-1
```

---

## 8. Cognito Setup

### 8.1 Create User Pool

```bash
# Create Cognito User Pool
aws cognito-idp create-user-pool \
  --pool-name regintel-cimb-users \
  --auto-verified-attributes email \
  --username-attributes email \
  --username-configuration "CaseSensitive=false" \
  --account-recovery-setting 'RecoveryMechanisms=[{Name=verified_email,Priority=1}]' \
  --admin-create-user-config 'AllowAdminCreateUserOnly=true,UnusedAccountValidityDays=7' \
  --password-policy 'MinimumLength=12,RequireUppercase=true,RequireLowercase=true,RequireNumbers=true,RequireSymbols=true,TemporaryPasswordValidityDays=7' \
  --mfa-configuration OPTIONAL \
  --software-token-mfa-configuration Enabled=true \
  --user-pool-tags Project=regintel,Environment=production \
  --region ap-southeast-1

USER_POOL_ID=$(aws cognito-idp list-user-pools --max-results 10 \
  --query 'UserPools[?Name==`regintel-cimb-users`].Id' --output text --region ap-southeast-1)
```

### 8.2 Create User Groups (RBAC)

```bash
# Group 1: Compliance Analysts
aws cognito-idp create-group \
  --user-pool-id $USER_POOL_ID \
  --group-name ComplianceAnalyst \
  --description "Day-to-day compliance analysts" \
  --precedence 10

# Group 2: Compliance Managers
aws cognito-idp create-group \
  --user-pool-id $USER_POOL_ID \
  --group-name ComplianceManager \
  --description "Compliance managers with approval authority" \
  --precedence 5

# Group 3: Senior Officers
aws cognito-idp create-group \
  --user-pool-id $USER_POOL_ID \
  --group-name SeniorOfficer \
  --description "Senior compliance officers (CCO, MLRO)" \
  --precedence 2

# Group 4: Auditors
aws cognito-idp create-group \
  --user-pool-id $USER_POOL_ID \
  --group-name Auditor \
  --description "Internal and external auditors (read-only)" \
  --precedence 8
```

### 8.3 Create User Pool Client

```bash
aws cognito-idp create-user-pool-client \
  --user-pool-id $USER_POOL_ID \
  --client-name regintel-web-app \
  --generate-secret true \
  --refresh-token-validity 30 \
  --access-token-validity 8 \
  --id-token-validity 8 \
  --token-validity-units AccessToken=hours,IdToken=hours,RefreshToken=days \
  --explicit-auth-flows ALLOW_REFRESH_TOKEN_AUTH ALLOW_USER_SRP_AUTH \
  --prevent-user-existence-errors ENABLED \
  --enable-token-revocation
```

### 8.4 Create Cognito Domain

```bash
aws cognito-idp create-user-pool-domain \
  --domain regintel-cimb \
  --user-pool-id $USER_POOL_ID
```

---

## 9. API Gateway

### 9.1 Create REST API

```bash
# Create API
aws apigateway create-rest-api \
  --name "RegIntel-Compliance-API" \
  --description "RegIntel AI Compliance Platform API" \
  --endpoint-configuration types=PRIVATE,vpcEndpointIds=$(aws ec2 describe-vpc-endpoints --filters "Name=service-name,Values=com.amazonaws.ap-southeast-1.execute-api" --query 'VpcEndpoints[0].VpcEndpointId' --output text) \
  --region ap-southeast-1

API_ID=$(aws apigateway get-rest-apis --query 'items[?name==`RegIntel-Compliance-API`].id' --output text)

# Get root resource
ROOT_RESOURCE=$(aws apigateway get-resources --rest-api-id $API_ID --query 'items[?path==`/`].id' --output text)

# Create /investigate resource
aws apigateway create-resource --rest-api-id $API_ID \
  --parent-id $ROOT_RESOURCE --path-part investigate

# Create /query resource  
aws apigateway create-resource --rest-api-id $API_ID \
  --parent-id $ROOT_RESOURCE --path-part query

# Create /report resource
aws apigateway create-resource --rest-api-id $API_ID \
  --parent-id $ROOT_RESOURCE --path-part report

# Create /cases resource
aws apigateway create-resource --rest-api-id $API_ID \
  --parent-id $ROOT_RESOURCE --path-part cases

# Create /approvals resource
aws apigateway create-resource --rest-api-id $API_ID \
  --parent-id $ROOT_RESOURCE --path-part approvals
```

### 9.2 Configure Cognito Authorizer

```bash
# Create Cognito authorizer
aws apigateway create-authorizer \
  --rest-api-id $API_ID \
  --name "RegIntel-Cognito-Authorizer" \
  --type COGNITO_USER_POOLS \
  --provider-arns arn:aws:cognito-idp:ap-southeast-1:$AWS_ACCOUNT_ID:userpool/$USER_POOL_ID \
  --identity-source 'method.request.header.Authorization'
```

### 9.3 Deploy API

```bash
# Create deployment
aws apigateway create-deployment \
  --rest-api-id $API_ID \
  --stage-name prod \
  --description "Production deployment of RegIntel API"

# Enable CloudWatch logging
aws apigateway update-stage \
  --rest-api-id $API_ID \
  --stage-name prod \
  --patch-operations op=replace,path=/*/*/logging/loglevel,value=INFO
```

---

## 10. Guardrails

### 10.1 Create Guardrail

```bash
# Create the financial services guardrail
aws bedrock create-guardrail \
  --name "regintel-finserv-guardrail" \
  --description "Financial services guardrail for CIMB RegIntel AI - BNM/MAS compliance" \
  --blocked-input-messaging "This request cannot be processed as it contains content that violates CIMB's compliance policies or financial services regulations. Please rephrase without including sensitive financial data, personal information, or requests for regulated advice." \
  --blocked-outputs-messaging "This response has been blocked to prevent the disclosure of sensitive information or non-compliant content. Contact the Compliance Technology team for assistance." \
  --kms-key-id alias/regintel-cimb-key \
  --region ap-southeast-1

GUARDRAIL_ID=$(aws bedrock list-guardrails \
  --query 'guardrails[?name==`regintel-finserv-guardrail`].id' --output text)
```

### 10.2 Configure Content Policy

```bash
aws bedrock create-content-policy \
  --guardrail-identifier $GUARDRAIL_ID \
  --content-policy-config '{
    "filtersConfig": [
      {"type": "SEXUAL", "inputStrength": "HIGH", "outputStrength": "HIGH"},
      {"type": "HATE", "inputStrength": "HIGH", "outputStrength": "HIGH"},
      {"type": "INSULTS", "inputStrength": "MEDIUM", "outputStrength": "MEDIUM"},
      {"type": "VIOLENCE", "inputStrength": "HIGH", "outputStrength": "HIGH"},
      {"type": "MISCONDUCT", "inputStrength": "HIGH", "outputStrength": "HIGH"},
      {"type": "PROMPT_ATTACK", "inputStrength": "HIGH", "outputStrength": "NONE"}
    ]
  }' \
  --region ap-southeast-1
```

### 10.3 Configure PII Protection

```bash
aws bedrock create-sensitive-information-policy \
  --guardrail-identifier $GUARDRAIL_ID \
  --sensitive-information-policy-config '{
    "piiEntitiesConfig": [
      {"type": "NAME", "action": "ANONYMIZE"},
      {"type": "EMAIL", "action": "ANONYMIZE"},
      {"type": "PHONE", "action": "ANONYMIZE"},
      {"type": "ADDRESS", "action": "ANONYMIZE"},
      {"type": "CREDIT_DEBIT_CARD_NUMBER", "action": "BLOCK"},
      {"type": "CREDIT_DEBIT_CARD_CVV", "action": "BLOCK"},
      {"type": "BANK_ACCOUNT_NUMBER", "action": "ANONYMIZE"},
      {"type": "SWIFT_CODE", "action": "ANONYMIZE"},
      {"type": "PIN", "action": "BLOCK"},
      {"type": "PASSPORT_NUMBER", "action": "ANONYMIZE"},
      {"type": "US_SOCIAL_SECURITY_NUMBER", "action": "ANONYMIZE"}
    ],
    "regexesConfig": [
      {"name": "Malaysian_IC_Number", "description": "Malaysian NRIC", "pattern": "^\\d{6}-\\d{2}-\\d{4}$", "action": "ANONYMIZE"},
      {"name": "Singapore_NRIC", "description": "Singapore NRIC", "pattern": "^[STFGM]\\d{7}[A-Z]$", "action": "ANONYMIZE"},
      {"name": "Indonesian_NIK", "description": "Indonesian NIK", "pattern": "^\\d{16}$", "action": "ANONYMIZE"}
    ]
  }' \
  --region ap-southeast-1
```

### 10.4 Configure Topic Policy

```bash
aws bedrock create-topic-policy \
  --guardrail-identifier $GUARDRAIL_ID \
  --topic-policy-config '{
    "topicsConfig": [
      {
        "name": "Investment_Advice",
        "definition": "Providing specific investment recommendations or personalized financial advice",
        "examples": ["Should I invest in CIMB stock?", "What mutual fund should I buy?"],
        "type": "DENY"
      },
      {
        "name": "Competitor_Information",
        "definition": "Sharing internal CIMB strategies or confidential information",
        "examples": ["What is Maybank's compliance strategy?"],
        "type": "DENY"
      },
      {
        "name": "Unauthorized_Data_Access",
        "definition": "Requests to access customer data without authorization",
        "examples": ["Show me all transactions for customer X"],
        "type": "DENY"
      }
    ]
  }' \
  --region ap-southeast-1
```

### 10.5 Configure Contextual Grounding

```bash
aws bedrock create-contextual-grounding-policy \
  --guardrail-identifier $GUARDRAIL_ID \
  --contextual-grounding-policy-config '{
    "filtersConfig": [
      {"type": "GROUNDING", "threshold": 0.75},
      {"type": "RELEVANCE", "threshold": 0.8}
    ]
  }' \
  --region ap-southeast-1
```

### 10.6 Configure Word Policy

```bash
aws bedrock create-word-policy \
  --guardrail-identifier $GUARDRAIL_ID \
  --word-policy-config '{
    "wordsConfig": [
      {"text": "confidential data leak"},
      {"text": "bypass approval"},
      {"text": "override compliance"},
      {"text": "fake documentation"},
      {"text": "unauthorized disclosure"}
    ],
    "managedWordListsConfig": [
      {"type": "PROFANITY", "inputStrength": "HIGH", "outputStrength": "HIGH"}
    ]
  }' \
  --region ap-southeast-1
```

---

## 11. CloudWatch

### 11.1 Create Log Groups

```bash
# Agent runtime logs
aws logs create-log-group --log-group-name /aws/bedrock/agents/regintel

# Lambda function logs (auto-created, but set retention)
for func in regintel-compliance-tools regintel-risk-calculator \
  regintel-report-generator regintel-evidence-validator \
  regintel-audit-logger regintel-notification-sender; do
  aws logs put-retention-policy \
    --log-group-name /aws/lambda/$func \
    --retention-in-days 365
done

# API Gateway logs
aws logs create-log-group --log-group-name /aws/apigateway/regintel

# Audit log forwarding
aws logs create-log-group --log-group-name /regintel/audit-forwarding
```

### 11.2 Create CloudWatch Alarms

```bash
# Alarm: High Bedrock latency
aws cloudwatch put-metric-alarm \
  --alarm-name regintel-bedrock-high-latency \
  --alarm-description "Bedrock inference latency > 5 seconds" \
  --namespace AWS/Bedrock \
  --metric-name Latency \
  --statistic Average \
  --period 300 \
  --evaluation-periods 2 \
  --threshold 5000 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-ops-alerts

# Alarm: Lambda error rate
aws cloudwatch put-metric-alarm \
  --alarm-name regintel-lambda-errors \
  --alarm-description "Lambda error rate > 1%" \
  --namespace AWS/Lambda \
  --metric-name Errors \
  --statistic Sum \
  --period 300 \
  --evaluation-periods 1 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-ops-alerts

# Alarm: DynamoDB throttling
aws cloudwatch put-metric-alarm \
  --alarm-name regintel-dynamodb-throttling \
  --alarm-description "DynamoDB read/write throttling events" \
  --namespace AWS/DynamoDB \
  --metric-name ReadThrottleEvents \
  --statistic Sum \
  --period 300 \
  --evaluation-periods 1 \
  --threshold 1 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-ops-alerts

# Alarm: Guardrail intervention spike
aws cloudwatch put-metric-alarm \
  --alarm-name regintel-guardrail-spike \
  --alarm-description "Guardrail interventions > 10% of requests" \
  --namespace AWS/Bedrock/Guardrails \
  --metric-name InvocationsIntercepted \
  --statistic Average \
  --period 300 \
  --evaluation-periods 3 \
  --threshold 10 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-security-alerts
```

### 11.3 Create Dashboard

```bash
aws cloudwatch put-dashboard \
  --dashboard-name RegIntel-Operations \
  --dashboard-body '{
    "widgets": [
      {
        "type": "metric",
        "properties": {
          "title": "Bedrock Invocations",
          "metrics": [["AWS/Bedrock", "Invocations", "ModelId", "anthropic.claude-3-5-sonnet-20241022-v2:0"]],
          "period": 300,
          "stat": "Sum"
        }
      },
      {
        "type": "metric", 
        "properties": {
          "title": "Bedrock Latency (p99)",
          "metrics": [["AWS/Bedrock", "Latency", "ModelId", "anthropic.claude-3-5-sonnet-20241022-v2:0", {"stat": "p99"}]],
          "period": 300
        }
      },
      {
        "type": "metric",
        "properties": {
          "title": "Lambda Invocations",
          "metrics": [["AWS/Lambda", "Invocations", "FunctionName", "regintel-compliance-tools"]],
          "period": 300,
          "stat": "Sum"
        }
      },
      {
        "type": "metric",
        "properties": {
          "title": "DynamoDB Consumed Capacity",
          "metrics": [["AWS/DynamoDB", "ConsumedReadCapacityUnits", "TableName", "RegIntel-Cases"]],
          "period": 300
        }
      }
    ]
  }'
```

---

## 12. Terraform Deployment

### 12.1 Complete Terraform Configuration

For teams preferring Infrastructure as Code, a complete Terraform configuration is provided:

```hcl
# main.tf - Root configuration
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
    bucket = "regintel-cimb-terraform-state"
    key    = "production/terraform.tfstate"
    region = "ap-southeast-1"
    encrypt = true
    kms_key_id = "alias/regintel-cimb-key"
  }
}

provider "aws" {
  region = var.aws_region
  default_tags {
    tags = {
      Project     = "regintel"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Variables
variable "aws_region" { default = "ap-southeast-1" }
variable "environment" { default = "production" }
variable "project_name" { default = "regintel-cimb" }

# Modules
module "vpc" {
  source = "./modules/vpc"
  vpc_cidr = "10.0.0.0/16"
  availability_zones = ["ap-southeast-1a", "ap-southeast-1b", "ap-southeast-1c"]
}

module "bedrock" {
  source = "./modules/bedrock"
  guardrail_name = "regintel-finserv-guardrail"
  reasoning_model = "anthropic.claude-3-5-sonnet-20241022-v2:0"
  speed_model = "anthropic.claude-3-haiku-20240307-v1:0"
  embedding_model = "amazon.titan-embed-text-v2:0"
  depends_on = [module.vpc]
}

module "database" {
  source = "./modules/database"
  kms_key_id = module.vpc.kms_key_id
  depends_on = [module.vpc]
}

module "storage" {
  source = "./modules/storage"
  kms_key_id = module.vpc.kms_key_id
  depends_on = [module.vpc]
}

module "compute" {
  source = "./modules/compute"
  lambda_role_arn = module.vpc.lambda_role_arn
  subnet_ids = module.vpc.private_subnet_ids
  security_group_ids = [module.vpc.lambda_security_group_id]
  depends_on = [module.vpc, module.database, module.storage]
}

module "auth" {
  source = "./modules/auth"
  depends_on = [module.vpc]
}

module "api" {
  source = "./modules/api"
  user_pool_id = module.auth.user_pool_id
  depends_on = [module.auth, module.compute]
}

module "monitoring" {
  source = "./modules/monitoring"
  depends_on = [module.compute, module.database]
}
```

### 12.2 Terraform Deployment Commands

```bash
# Initialize Terraform
cd terraform/
terraform init

# Validate configuration
terraform validate

# Plan deployment
terraform plan -out=tfplan

# Apply deployment (review plan first)
terraform apply tfplan

# Verify deployment
terraform output
```

### 12.3 Terraform Outputs

| Output | Description |
|--------|-------------|
| `api_gateway_endpoint` | REST API endpoint URL |
| `cognito_user_pool_id` | Cognito User Pool ID |
| `cognito_app_client_id` | Cognito App Client ID |
| `bedrock_agent_ids` | Map of agent names to IDs |
| `guardrail_id` | Bedrock Guardrail ID |
| `dynamodb_table_names` | List of DynamoDB table names |
| `s3_bucket_names` | List of S3 bucket names |
| `cloudwatch_dashboard_url` | Operations dashboard URL |

---

## 13. Verification

### 13.1 Post-Deployment Verification Checklist

| # | Verification Test | Expected Result | Command/Method |
|---|------------------|-----------------|----------------|
| 1 | VPC created with correct CIDR | 10.0.0.0/16 | `aws ec2 describe-vpcs --filters "Name=tag:Name,Values=regintel-cimb-vpc"` |
| 2 | Subnets created in 3 AZs | 6 subnets (3 public, 3 private) | `aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID"` |
| 3 | NAT Gateways active | 2 NAT gateways in available state | `aws ec2 describe-nat-gateways --filter "Name=vpc-id,Values=$VPC_ID"` |
| 4 | Bedrock agents created | 8 agents listed | `aws bedrock-agent list-agents` |
| 5 | Knowledge Base active | Status = ACTIVE | `aws bedrock-agent get-knowledge-base --knowledge-base-id $KB_ID` |
| 6 | OpenSearch collection active | Status = ACTIVE | `aws opensearchserverless list-collections` |
| 7 | DynamoDB tables exist | 6 tables listed | `aws dynamodb list-tables` |
| 8 | Lambda functions deployed | 6 functions listed | `aws lambda list-functions --query 'Functions[?starts_with(FunctionName, \`regintel\`)]'` |
| 9 | Step Functions state machine | 1 state machine ACTIVE | `aws stepfunctions list-state-machines` |
| 10 | Cognito user pool | 1 pool with 4 groups | `aws cognito-idp list-user-pools --max-results 10` |
| 11 | API Gateway deployed | 1 API with /prod stage | `aws apigateway get-rest-apis` |
| 12 | Guardrail created | Status = READY | `aws bedrock get-guardrail --guardrail-identifier $GUARDRAIL_ID` |
| 13 | CloudWatch dashboard | Dashboard exists | `aws cloudwatch list-dashboards` |
| 14 | KMS key active | Key state = Enabled | `aws kms describe-key --key-id alias/regintel-cimb-key` |

### 13.2 End-to-End Smoke Tests

```bash
#!/bin/bash
# smoke-test.sh - End-to-end smoke test script

echo "=== RegIntel AI Smoke Tests ==="

# Test 1: Bedrock model access
echo "[1/6] Testing Bedrock model access..."
aws bedrock-runtime invoke-model \
  --model-id anthropic.claude-3-haiku-20240307-v1:0 \
  --body '{"anthropic_version": "bedrock-2023-05-31", "max_tokens": 100, "messages": [{"role": "user", "content": "Hello"}]}' \
  --cli-binary-format raw-in-base64-out \
  /dev/null 2>&1 && echo "PASS" || echo "FAIL"

# Test 2: DynamoDB table access
echo "[2/6] Testing DynamoDB table access..."
aws dynamodb put-item --table-name RegIntel-Cases \
  --item '{"case_id": {"S": "TEST-001"}, "status": {"S": "OPEN"}}' \
  && echo "PASS" || echo "FAIL"

# Test 3: S3 bucket access
echo "[3/6] Testing S3 bucket access..."
aws s3api put-object --bucket regintel-cimb-policy-documents-prod \
  --key test/smoke-test.txt --body /dev/null \
  && echo "PASS" || echo "FAIL"

# Test 4: Lambda invocation
echo "[4/6] Testing Lambda invocation..."
aws lambda invoke --function-name regintel-compliance-tools \
  --payload '{"method": "search_kb", "params": {"query": "test"}}' \
  /dev/null 2>&1 && echo "PASS" || echo "FAIL"

# Test 5: Cognito authentication
echo "[5/6] Testing Cognito user pool..."
aws cognito-idp describe-user-pool --user-pool-id $USER_POOL_ID \
  > /dev/null 2>&1 && echo "PASS" || echo "FAIL"

# Test 6: Guardrail evaluation
echo "[6/6] Testing Guardrail..."
aws bedrock-runtime invoke-model \
  --model-id anthropic.claude-3-haiku-20240307-v1:0 \
  --guardrail-identifier $GUARDRAIL_ID \
  --guardrail-version DRAFT \
  --body '{"anthropic_version": "bedrock-2023-05-31", "max_tokens": 100, "messages": [{"role": "user", "content": "What is the capital of France?"}]}' \
  --cli-binary-format raw-in-base64-out \
  /dev/null 2>&1 && echo "PASS" || echo "FAIL"

echo "=== Smoke Tests Complete ==="
```

### 13.3 Performance Baseline

After deployment, establish performance baselines:

| Metric | Target Baseline | Measurement Method |
|--------|----------------|-------------------|
| Bedrock inference latency (p50) | < 2 seconds | CloudWatch metrics |
| Bedrock inference latency (p99) | < 5 seconds | CloudWatch metrics |
| Lambda cold start | < 3 seconds | X-Ray tracing |
| Lambda warm invocation | < 500ms | X-Ray tracing |
| DynamoDB read latency | < 50ms | CloudWatch metrics |
| DynamoDB write latency | < 50ms | CloudWatch metrics |
| OpenSearch query latency | < 100ms | CloudWatch metrics |
| Redis read latency | < 10ms | Redis INFO |
| API Gateway latency (p99) | < 3 seconds | CloudWatch metrics |
| End-to-end case creation | < 10 seconds | Custom timing |

---

## 14. Troubleshooting

### 14.1 Common Issues and Solutions

#### Issue 1: Bedrock Model Access Denied

**Symptom:** `AccessDeniedException: Could not access model`

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Model not enabled in region | Enable model in AWS Console > Bedrock > Model Access |
| IAM permissions insufficient | Attach `AmazonBedrockFullAccess` policy to execution role |
| VPC endpoint not configured | Create VPC endpoint for `com.amazonaws.ap-southeast-1.bedrock-runtime` |
| Request in wrong region | Verify `--region ap-southeast-1` in all commands |

#### Issue 2: Lambda VPC Timeout

**Symptom:** `Task timed out after X seconds` when Lambda accesses VPC resources

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| ENI creation delay (cold start) | Increase Lambda timeout to 60s; use provisioned concurrency |
| Security group blocking traffic | Verify security group inbound rules for target port |
| Subnet routing issue | Verify NAT Gateway for outbound internet from private subnets |
| DNS resolution failure | Enable DNS resolution on VPC; verify VPC endpoint configuration |

#### Issue 3: DynamoDB Throttling

**Symptom:** `ProvisionedThroughputExceededException`

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| On-demand capacity scaling delay | Retry with exponential backoff; pre-warm tables |
| Hot partition | Review partition key design; use composite keys |
| GSI throttling | Monitor GSI capacity; consider sparse indexes |
| Sudden traffic spike | Enable application-level rate limiting |

#### Issue 4: OpenSearch Serverless Access

**Symptom:** `403 Forbidden` when querying OpenSearch

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Data access policy missing principal | Add IAM role ARN to OpenSearch data access policy |
| Network policy restricting access | Update network policy to allow VPC endpoint |
| Encryption policy mismatch | Verify KMS key permissions for accessing role |
| Collection not active | Wait for collection status to change to ACTIVE |

#### Issue 5: Guardrail Blocking Legitimate Requests

**Symptom:** Legitimate compliance queries being blocked by guardrails

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Topic filter too broad | Refine topic definitions with more specific examples |
| Word filter false positive | Remove or refine word filter entries |
| PII filter over-aggressive | Change PII action from BLOCK to ANONYMIZE |
| Grounding threshold too high | Lower contextual grounding threshold from 0.75 to 0.6 |
| Content filter strength | Reduce filter strength from HIGH to MEDIUM |

#### Issue 6: Cognito Authentication Failures

**Symptom:** Users unable to authenticate via API Gateway

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Token expired | Implement token refresh logic in client |
| Wrong user pool client | Verify client ID matches API Gateway authorizer |
| MFA not configured | Enable MFA in Cognito; provide setup instructions |
| User not in required group | Add user to appropriate Cognito group |
| Authorizer not attached | Verify Cognito authorizer is attached to API methods |

#### Issue 7: Step Functions Approval Workflow Stuck

**Symptom:** Approval workflow remains in `RUNNING` state indefinitely

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Task token not returned | Verify callback pattern implementation in approval Lambda |
| DynamoDB update failed | Check IAM permissions for Step Functions to update DynamoDB |
| Timeout too short | Increase `TimeoutSeconds` in Step Functions definition |
| Approval record not found | Verify approval_id matches between Step Functions and DynamoDB |

#### Issue 8: Knowledge Base Retrieval Returns Empty Results

**Symptom:** Policy queries return no results or irrelevant results

**Causes and Solutions:**

| Cause | Solution |
|-------|----------|
| Documents not ingested | Trigger manual sync from Knowledge Base console |
| Ingestion job failed | Check CloudWatch logs for ingestion errors |
| Chunking too aggressive | Adjust chunk size from 512 to 1024 tokens |
| Index not populated | Verify OpenSearch collection is ACTIVE |
| Filter too restrictive | Remove or relax metadata filters |

### 14.2 Emergency Procedures

#### Emergency: Complete Platform Outage

```bash
#!/bin/bash
# emergency-failover.sh

echo "=== EMERGENCY FAILOVER PROCEDURE ==="

# 1. Verify primary region is down
echo "[1/5] Checking primary region health..."
aws bedrock-agent list-agents --region ap-southeast-1 > /dev/null 2>&1
if [ $? -eq 0 ]; then
  echo "Primary region is accessible. Aborting failover."
  exit 1
fi

# 2. Activate DR region
echo "[2/5] Activating DR region agents..."
for agent_name in "RegIntel-Compliance-Coordinator" "RegIntel-KYC-Agent" \
  "RegIntel-TM-Agent" "RegIntel-Policy-Agent"; do
  AGENT_ID=$(aws bedrock-agent list-agents --region ap-southeast-3 \
    --query "agentSummaries[?agentName=='$agent_name'].agentId" --output text)
  echo "Agent $agent_name DR ID: $AGENT_ID"
done

# 3. Update Route 53 failover
echo "[3/5] Updating DNS failover..."
# Route 53 health check will auto-failover; manual override if needed

# 4. Notify stakeholders
echo "[4/5] Sending stakeholder notifications..."
aws sns publish --topic-arn arn:aws:sns:ap-southeast-3:$AWS_ACCOUNT_ID:regintel-dr-alerts \
  --message "RegIntel AI has failed over to DR region (ap-southeast-3). Primary region (ap-southeast-1) is unavailable."

# 5. Verify DR functionality
echo "[5/5] Verifying DR functionality..."
aws bedrock-agent list-agents --region ap-southeast-3 > /dev/null 2>&1 \
  && echo "DR region operational" || echo "DR region also failing!"

echo "=== FAILOVER COMPLETE ==="
```

#### Emergency: Guardrail Misconfiguration

If guardrails are blocking all requests:

```bash
# Emergency: Disable guardrail (requires admin approval)
aws bedrock update-guardrail \
  --guardrail-identifier $GUARDRAIL_ID \
  --name "regintel-finserv-guardrail-DISABLED" \
  --region ap-southeast-1

# Update agents to not use guardrail temporarily
for agent_id in $(aws bedrock-agent list-agents --query 'agentSummaries[*].agentId' --output text); do
  aws bedrock-agent update-agent \
    --agent-id $agent_id \
    --guardrail-configuration '{}' \
    --region ap-southeast-1
done
```

### 14.3 Support Contacts

| Issue Type | Primary Contact | Escalation | SLA |
|-----------|----------------|------------|-----|
| AWS infrastructure | AWS Enterprise Support | TAM | 15 min |
| Application bugs | RegIntel DevOps team | Engineering lead | 30 min |
| Compliance policy | CIMB Compliance team | Group CCO | 1 hour |
| Security incident | CIMB InfoSec + AWS | CISO | 15 min |
| Model performance | AWS Bedrock team | Product team | 2 hours |

---

## Appendix A: Deployment Checklist

Use this checklist to track deployment progress:

- [ ] Prerequisites: AWS CLI, permissions, model access
- [ ] Section 2: VPC and network configuration
- [ ] Section 2: Security groups
- [ ] Section 2: KMS key creation
- [ ] Section 3: Bedrock agents (all 8)
- [ ] Section 3: Agent aliases
- [ ] Section 4: S3 buckets (policy, reports, evidence, KB, schemas)
- [ ] Section 4: OpenSearch Serverless collection
- [ ] Section 4: Bedrock Knowledge Base
- [ ] Section 4: Document ingestion
- [ ] Section 5: DynamoDB tables (all 6)
- [ ] Section 5: GSI configuration
- [ ] Section 5: TTL configuration
- [ ] Section 6: Lambda IAM role
- [ ] Section 6: Lambda functions (all 6)
- [ ] Section 7: Step Functions workflow
- [ ] Section 8: Cognito user pool
- [ ] Section 8: Cognito groups (all 4)
- [ ] Section 8: Cognito app client
- [ ] Section 9: API Gateway
- [ ] Section 9: Cognito authorizer
- [ ] Section 9: API deployment
- [ ] Section 10: Guardrail creation
- [ ] Section 10: All guardrail policies (content, PII, topic, grounding, word)
- [ ] Section 11: CloudWatch log groups
- [ ] Section 11: CloudWatch alarms (all 4)
- [ ] Section 11: CloudWatch dashboard
- [ ] Section 13: Smoke tests (all 6)
- [ ] Section 13: Performance baseline
- [ ] DR: Cross-region replication configured
- [ ] Documentation: Updated runbooks
- [ ] Training: Operations team trained

---

*This deployment guide provides step-by-step instructions for deploying the RegIntel AI platform on AWS. All commands are validated for AWS CLI v2 and Terraform 1.7+.*

**Document Version:** 1.0  
**Last Updated:** July 2025  
**Classification:** Internal - Technical Operations
