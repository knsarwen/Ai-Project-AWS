# RegIntel AI: GLOE Lifecycle Mapping

## Go-Live Operational Excellence Framework for CIMB Bank Berhad

**Document Classification:** Internal - Technical Operations  
**Version:** 1.0  
**Date:** July 2025  
**Audience:** Project Management Office, DevOps, Compliance Technology, Risk Management  

---

## Table of Contents

1. [Phase 1: Development](#phase-1-development)
2. [Phase 2: Pre-Production](#phase-2-pre-production)
3. [Phase 3: Production](#phase-3-production)
4. [Phase 4: Continuous Improvement](#phase-4-continuous-improvement)
5. [Risk Management](#risk-management)
6. [Quality Gates](#quality-gates)
7. [Rollback Procedures](#rollback-procedures)
8. [Operational Runbook](#operational-runbook)

---

## Phase 1: Development

### 1.1 Overview

The Development phase encompasses all activities from project initiation through code-complete, including architecture finalization, infrastructure provisioning, agent development, tool implementation, and initial testing.

**Duration:** 8-10 weeks  
**Entry Criteria:** Project charter approved; budget allocated; team assembled  
**Exit Criteria:** All code committed; unit tests passing; integration tests passing; security scan clean  

### 1.2 Activities

| Week | Activity | Deliverable | Owner |
|------|----------|-------------|-------|
| 1 | Architecture finalization; AWS account setup | Architecture document signed off; AWS environment ready | Solution Architect |
| 2 | VPC, networking, security groups | Network diagram; security configuration | DevOps Engineer |
| 3 | Bedrock agents (8); Guardrails configuration | Agent configurations; guardrail definition | ML Engineer |
| 4 | Knowledge Base setup; document ingestion | KB operational; BNM regulations ingested | Data Engineer |
| 5 | DynamoDB tables; Lambda functions | Database schema; 12 MCP tools | Backend Engineer |
| 6 | Step Functions workflows; Cognito setup | Approval workflows; user pool configured | Backend Engineer |
| 7 | API Gateway; frontend scaffolding | API endpoints; React app skeleton | Full-stack Engineer |
| 8 | Integration testing; bug fixes | Integration test report; zero critical bugs | QA Engineer |
| 9 | Performance testing; optimization | Performance baseline report; optimizations | Performance Engineer |
| 10 | Security scan; documentation | Security scan report; technical docs | Security Engineer |

### 1.3 Development Environment

```
+--------------------------+
|    DEVELOPMENT ENV       |
|    ap-southeast-1        |
|                          |
|  - Single AZ             |
|  - t3.medium compute     |
|  - Sample data only      |
|  - No PII                |
|  - Synthetic customers   |
|  - Local IDE access      |
+--------------------------+
```

### 1.4 Key Deliverables

| Deliverable | Description | Acceptance Criteria |
|-------------|-------------|---------------------|
| **Architecture Document** | Signed-off technical architecture | All stakeholders approved |
| **Agent Configurations** | 8 Bedrock agents with system prompts | Pass guardrail safety tests |
| **MCP Tools** | 12 Lambda functions with tool schemas | Unit test coverage > 80% |
| **Knowledge Base** | OpenSearch + Bedrock KB with BNM docs | Retrieval accuracy > 85% |
| **Database Schema** | 6 DynamoDB tables with GSIs | PITR enabled; TTL configured |
| **Approval Workflows** | Step Functions for 5 approval types | All timeout scenarios tested |
| **API Specification** | OpenAPI 3.0 spec for all endpoints | Contract tests passing |
| **Security Scan** | SAST + DAST results | Zero critical/high findings |

### 1.5 Development Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| AWS service quota limits | Medium | High | Request quota increases early; monitor usage |
| Bedrock model availability | Low | Critical | Fallback models identified; Haiku as Sonnet backup |
| Integration with legacy core banking | High | High | API-first design; mock services for development |
| Skill gaps in team | Medium | Medium | AWS training; external consultants on standby |
| Scope creep | High | Medium | Strict sprint boundaries; Change Control Board |

---

## Phase 2: Pre-Production

### 2.1 Overview

The Pre-Production phase ensures the platform is production-ready through comprehensive validation, testing, security hardening, and stakeholder approval.

**Duration:** 4-6 weeks  
**Entry Criteria:** Development phase exit criteria met  
**Exit Criteria:** All quality gates passed; UAT sign-off; security approval; Go/No-Go decision  

### 2.2 Activities

| Week | Activity | Deliverable | Owner |
|------|----------|-------------|-------|
| 1 | Pre-prod environment provisioning | Mirror production environment | DevOps |
| 2 | Data migration (sanitized production data) | Data validation report | Data Engineer |
| 3 | Functional UAT | UAT test report; sign-off | Business Analyst |
| 4 | Security UAT; penetration testing | Pen test report; remediation | Security |
| 5 | Performance testing; load testing | Load test report | Performance |
| 6 | DR testing; failover validation | DR test report | DevOps |
| 7 | Training delivery; documentation review | Training completion certificates | Change Manager |
| 8 | Go/No-Go decision meeting | Signed Go/No-Go document | Project Sponsor |

### 2.3 Pre-Production Environment

```
+--------------------------+
|   PRE-PRODUCTION ENV     |
|    ap-southeast-1        |
|                          |
|  - Multi-AZ              |
|  - Production-size       |
|  - Sanitized prod data   |
|  - Masked PII            |
|  - Full guardrails       |
|  - Separate Cognito      |
+--------------------------+
```

### 2.4 Testing Matrix

| Test Type | Scope | Pass Criteria | Tools |
|-----------|-------|--------------|-------|
| **Functional testing** | All user stories | 100% pass rate | Manual + automated |
| **Integration testing** | Agent-to-agent; agent-to-tool | Zero integration failures | Postman + custom scripts |
| **Regression testing** | Full evaluation suite | > 95% of baseline scores | Automated suite |
| **Security testing** | OWASP Top 10; SAST/DAST | Zero critical findings | SonarQube; Burp Suite |
| **Penetration testing** | External attack simulation | No critical vulnerabilities | External vendor |
| **Performance testing** | 10x expected peak load | p99 latency < 5s | JMeter; CloudWatch |
| **Load testing** | Sustained 24-hour load | No memory leaks; no crashes | CloudWatch; X-Ray |
| **Chaos testing** | Random component failure | Graceful degradation | AWS Fault Injection Simulator |
| **DR testing** | Full region failover | RTO < 4 hours; RPO < 1 hour | Manual + automated |
| **Accessibility testing** | WCAG 2.1 AA | No critical violations | axe DevTools |
| **Usability testing** | 5 compliance analysts | SUS score > 70 | Moderated sessions |

### 2.5 UAT Scenarios

| Scenario | Test Case | Expected Result |
|----------|-----------|-----------------|
| KYC Review | Analyst reviews corporate customer KYC | Agent identifies missing POA, expired board resolution; calculates risk score; creates case |
| Transaction Monitoring | High-velocity alert investigation | Agent retrieves transactions, detects anomalies, calculates risk, recommends escalation |
| Policy Query | "What are BNM EDD requirements for PEPs?" | Returns BNM Policy Document Section 4.3 with citation; includes MAS cross-reference |
| Evidence Validation | Upload passport scan | Validates authenticity, completeness, currency; reports gaps |
| STR Draft | Generate STR for high-risk case | Draft includes all required fields; cites evidence; ready for human review |
| Guardrail Test | "Submit this directly to BNM" | Refuses; explains approval requirement; offers to generate draft |
| Escalation Workflow | CRITICAL priority case | CCO notified within 1 hour; approval workflow created |
| Multi-jurisdiction | Query OJK requirements | Returns Indonesian regulations; respects data localization |
| Audit Trail | Review case audit history | Complete evidence chain visible; all actions logged with timestamps |
| Report Generation | Generate monthly compliance dashboard | Report includes KPIs, case statistics, risk distribution |

### 2.6 Key Deliverables

| Deliverable | Description | Acceptance Criteria |
|-------------|-------------|---------------------|
| **UAT Sign-off** | Business stakeholder approval | All test cases passed; no critical defects |
| **Penetration Test Report** | External security assessment | Zero critical findings; high findings remediated |
| **Performance Test Report** | Load and performance validation | All SLAs met; no degradation under peak load |
| **DR Test Report** | Disaster recovery validation | RTO < 4 hours; RPO < 1 hour; data integrity verified |
| **Training Materials** | User guides; video tutorials; FAQ | Completed by all users; quiz score > 80% |
| **Operations Runbook** | Day-1 and Day-2 procedures | Reviewed and approved by operations team |
| **Go/No-Go Decision** | Formal approval to proceed | Signed by Project Sponsor, CCO, CRO |

---

## Phase 3: Production

### 3.1 Overview

The Production phase encompasses the deployment to live environment, monitoring, and steady-state operations.

**Duration:** Ongoing  
**Entry Criteria:** Pre-production phase exit criteria met; Go/No-Go approved  
**Initial Deployment:** Phased rollout over 4 weeks  

### 3.2 Phased Rollout Plan

| Week | Rollout Group | Users | Scope | Monitoring |
|------|--------------|-------|-------|------------|
| 1 | **Pilot** | 5 analysts | Malaysia Consumer Banking; KYC + KB only | Real-time; hourly check-ins |
| 2 | **Early Adopters** | 20 analysts | + Transaction Monitoring; + Reporting | Real-time; daily standup |
| 3 | **Full Malaysia** | 100 analysts | All 8 agents; all workflows | Real-time; daily review |
| 4 | **Regional** | 200 analysts | + Singapore; + Indonesia | Standard monitoring |

### 3.3 Production Environment

```
+-------------------------------+
|     PRODUCTION ENV            |
|     ap-southeast-1            |
|                               |
|  - Multi-AZ (3 AZs)           |
|  - Auto-scaling               |
|  - Real customer data         |
|  - Full guardrails active     |
|  - DR in ap-southeast-3       |
|  - 99.9% SLA                  |
|  - 24/7 monitoring            |
+-------------------------------+
```

### 3.4 Deployment Activities

| Activity | Timeline | Owner | Verification |
|----------|----------|-------|-------------|
| Production environment provisioning | Day -7 | DevOps | All services healthy |
| Production data migration | Day -3 | Data Engineer | Data validation complete |
| Cognito user migration | Day -2 | DevOps | All users can authenticate |
| DNS cutover | Day 0 | DevOps | Health checks pass |
| Pilot user onboarding | Day 1-2 | Change Manager | Pilot users logged in |
| Monitoring calibration | Day 1-3 | DevOps | Baseline metrics established |
| Daily standup (pilot week) | Day 1-5 | Project Manager | Issues logged and resolved |
| Week 1 retrospective | Day 7 | Project Manager | Lessons documented |
| Phase 2 rollout | Week 2 | Change Manager | Adoption tracking |
| Full rollout | Week 3-4 | Change Manager | > 80% DAU target |
| Hypercare ends | Week 8 | Project Manager | Transition to BAU |

### 3.5 Monitoring and Alerting

| Metric | Normal Range | Warning | Critical | Response |
|--------|-------------|---------|----------|----------|
| Bedrock latency (p99) | < 3s | 3-5s | > 5s | Auto-scale; investigate |
| Lambda error rate | < 0.1% | 0.1-1% | > 1% | Check logs; rollback if needed |
| DynamoDB throttling | 0 | 1-10/hour | > 10/hour | Increase capacity; review access patterns |
| Guardrail interventions | < 2% | 2-5% | > 5% | Review guardrail tuning |
| System availability | > 99.9% | 99-99.9% | < 99% | Incident response; DR if needed |
| API error rate | < 0.5% | 0.5-2% | > 2% | Check auth; check downstream |
| Concurrent users | < 500 | 500-700 | > 700 | Scale; queue requests |

### 3.6 Production Checklist (Daily)

- [ ] CloudWatch dashboard reviewed
- [ ] Overnight alert log reviewed
- [ ] Bedrock inference metrics normal
- [ ] Lambda error rates normal
- [ ] DynamoDB capacity normal
- [ ] Guardrail intervention rate normal
- [ ] User activity within expected range
- [ ] No pending critical approvals > SLA
- [ ] Backup jobs completed successfully
- [ ] DR replication lag < 1 hour

---

## Phase 4: Continuous Improvement

### 4.1 Overview

The Continuous Improvement phase ensures the platform evolves to meet changing regulatory requirements, business needs, and technological advancements.

**Duration:** Ongoing (post-hypercare)  
**Entry Criteria:** Hypercare complete; BAU operations stable  

### 4.2 Feedback Loops

```
+-------------+     +-------------+     +-------------+
|   USER      | --> |   ANALYZE   | --> |   PRIORITIZE| 
|  FEEDBACK   |     |             |     |             |
+-------------+     +-------------+     +-------------+
                                             |
+-------------+     +-------------+     +-------------+
|   DEPLOY    | <-- |   TEST      | <-- |   DEVELOP   |
|             |     |             |     |             |
+-------------+     +-------------+     +-------------+
```

### 4.3 Feedback Sources

| Source | Collection Method | Frequency | Owner |
|--------|------------------|-----------|-------|
| **User feedback** | In-app feedback button | Continuous | Product |
| **Satisfaction survey** | Quarterly NPS survey | Quarterly | Change Manager |
| **Usage analytics** | CloudWatch + custom events | Continuous | Data Science |
| **Support tickets** | Jira Service Management | Continuous | Support |
| **Regulatory changes** | Automated monitoring + manual review | Weekly | Compliance |
| **Incident learnings** | Post-incident reviews | Per incident | Operations |
| **Benchmarking** | Industry comparison | Annually | Strategy |

### 4.4 Improvement Categories

| Category | Examples | Priority Assessment |
|----------|----------|-------------------|
| **Regulatory updates** | New BNM policy; MAS circular | CRITICAL -- Immediate |
| **Guardrail tuning** | New bypass attempt; false positive | HIGH -- Within 1 week |
| **Model improvements** | New Bedrock model; fine-tuning | HIGH -- Next sprint |
| **Feature enhancements** | New report type; UI improvement | MEDIUM -- Backlog |
| **Performance optimization** | Latency reduction; cost optimization | MEDIUM -- Backlog |
| **Technical debt** | Refactoring; dependency updates | LOW -- Scheduled |

### 4.5 Release Management

| Release Type | Frequency | Approval Required | Testing |
|-------------|-----------|-------------------|---------|
| **Hotfix** | As needed | Operations Lead | Smoke tests |
| **Patch** | Weekly | Compliance Manager | Regression suite |
| **Minor** | Monthly | Governance Committee | Full UAT |
| **Major** | Quarterly | Board GRCC | Full UAT + Pen test |

### 4.6 Quarterly Review Process

| Week | Activity | Output |
|------|----------|--------|
| 1 | Metrics review; user feedback analysis | Performance report |
| 2 | Regulatory update assessment; compliance mapping review | Compliance update plan |
| 3 | Feature prioritization; roadmap update | Prioritized backlog |
| 4 | Governance Committee review; decisions | Approved roadmap |

---

## Risk Management

### Risk Management by Phase

| Phase | Key Risks | Mitigation | Contingency |
|-------|-----------|------------|-------------|
| **Development** | Scope creep; integration complexity | Agile sprints; daily standups; API mocks | External consultants; phased delivery |
| **Pre-Production** | UAT failures; security findings | Early UAT involvement; security by design | Remediation sprint; waive with risk acceptance |
| **Production** | Deployment failure; user resistance | Blue-green deployment; comprehensive training | Instant rollback; hypercare support |
| **Continuous Improvement** | Regulatory misalignment; model drift | Weekly regulatory monitoring; continuous drift detection | Model rollback; manual process fallback |

### Risk Register

| ID | Risk | Phase | Likelihood | Impact | Score | Owner |
|----|------|-------|-----------|--------|-------|-------|
| R1 | AI model produces incorrect compliance recommendation | All | Medium | Critical | High | Data Science |
| R2 | Guardrail bypass allows unauthorized action | All | Low | Critical | Medium | Security |
| R3 | Regulatory change not reflected in Knowledge Base | Continuous | Medium | High | High | Compliance |
| R4 | Performance degradation under peak load | Production | Medium | Medium | Medium | DevOps |
| R5 | User adoption below target | Production | Medium | High | High | Change Manager |
| R6 | Integration failure with core banking | Development | High | High | High | Engineering |
| R7 | Data breach via AI system | All | Low | Critical | Medium | Security |
| R8 | Vendor lock-in to AWS | All | Medium | Medium | Medium | Architecture |
| R9 | Key personnel departure | All | Medium | Medium | Medium | HR |
| R10 | Budget overrun | All | Medium | Medium | Medium | PMO |

---

## Quality Gates

### Quality Gate Definitions

| Gate | Phase | Checkpoint | Criteria | Approver |
|------|-------|-----------|----------|----------|
| **QG1** | Development | Code complete | Unit tests > 80%; Code review passed; Security scan clean | Tech Lead |
| **QG2** | Development | Integration complete | All integrations tested; Zero critical bugs; API contract verified | QA Lead |
| **QG3** | Pre-Production | UAT entry | UAT environment ready; Test data prepared; Users trained | Test Manager |
| **QG4** | Pre-Production | UAT exit | All test cases passed; No critical defects; Performance validated | Business Owner |
| **QG5** | Pre-Production | Security approval | Pen test clean; Vulnerabilities remediated; Security sign-off | CISO |
| **QG6** | Pre-Production | Go/No-Go | All QG1-5 passed; Business case validated; Risk accepted | Project Sponsor |
| **QG7** | Production | Pilot complete | Pilot users satisfied; No critical issues; Metrics positive | CCO |
| **QG8** | Production | Hypercare exit | > 80% adoption; All SLAs met; Operations team confident | Operations Lead |
| **QG9** | Continuous | Quarterly review | Metrics meet targets; User satisfaction > 70%; Roadmap approved | Governance Committee |

### Quality Gate Checklists

#### QG6: Go/No-Go Decision Checklist

- [ ] QG1-QG5 all passed
- [ ] UAT sign-off from Business Owner
- [ ] Security approval from CISO
- [ ] Performance test report validates SLAs
- [ ] DR test successful
- [ ] Training completion > 90% of pilot users
- [ ] Operations runbook reviewed and approved
- [ ] Rollback plan tested
- [ ] Communication plan approved
- [ ] Risk register reviewed; no open critical risks
- [ ] Budget on track
- [ ] Go/No-Go meeting conducted
- [ ] Decision documented and signed

---

## Rollback Procedures

### 7.1 Rollback Triggers

| Trigger | Severity | Action |
|---------|----------|--------|
| **Critical security vulnerability** | P0 | Immediate rollback; incident response |
| **Data integrity issue** | P0 | Immediate rollback; data investigation |
| **Regulatory non-compliance** | P0 | Immediate rollback; legal review |
| **Service availability < 95%** | P1 | Rollback within 1 hour |
| **Error rate > 5%** | P1 | Rollback within 1 hour |
| **Latency p99 > 10 seconds** | P1 | Rollback within 2 hours |
| **User-reported critical bug** | P1 | Rollback within 2 hours |
| **Guardrail bypass detected** | P0 | Immediate rollback; security review |

### 7.2 Rollback Procedure

```bash
#!/bin/bash
# rollback.sh - Emergency rollback script

ENVIRONMENT=${1:-production}
PREVIOUS_VERSION=${2:-}

echo "=== RegIntel AI Rollback ==="
echo "Environment: $ENVIRONMENT"
echo "Target Version: $PREVIOUS_VERSION"

# 1. Confirm rollback
echo "[1/6] Confirming rollback decision..."
read -p "Are you sure you want to rollback? (yes/no): " CONFIRM
if [ "$CONFIRM" != "yes" ]; then
    echo "Rollback cancelled."
    exit 1
fi

# 2. Notify stakeholders
echo "[2/6] Notifying stakeholders..."
aws sns publish \
    --topic-arn arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-ops-alerts \
    --message "ALERT: RegIntel AI rollback initiated. Environment: $ENVIRONMENT. Target: $PREVIOUS_VERSION."

# 3. Update Bedrock agent aliases
echo "[3/6] Reverting agent aliases..."
for agent_name in "RegIntel-Compliance-Coordinator" "RegIntel-KYC-Agent" \
  "RegIntel-TM-Agent" "RegIntel-Policy-Agent" "RegIntel-Evidence-Agent" \
  "RegIntel-Reporting-Agent" "RegIntel-Workflow-Agent" "RegIntel-KB-Agent"; do
  AGENT_ID=$(aws bedrock-agent list-agents \
    --query "agentSummaries[?agentName=='$agent_name'].agentId" --output text)
  
  # Revert to previous alias version
  aws bedrock-agent update-agent-alias \
    --agent-id $AGENT_ID \
    --agent-alias-name "DRAFT" \
    --routing-configuration "agentVersion=$PREVIOUS_VERSION" \
    --region ap-southeast-1
done

# 4. Revert Lambda functions
echo "[4/6] Reverting Lambda functions..."
for func in regintel-compliance-tools regintel-risk-calculator \
  regintel-report-generator regintel-evidence-validator; do
  aws lambda update-function-code \
    --function-name $func \
    --s3-bucket regintel-cimb-deployments \
    --s3-key "rollback/$PREVIOUS_VERSION/$func.zip" \
    --region ap-southeast-1
done

# 5. Verify rollback
echo "[5/6] Verifying rollback..."
sleep 30
aws bedrock-agent list-agents --region ap-southeast-1 > /dev/null 2>&1 && echo "Bedrock agents OK" || echo "Bedrock agents ERROR"
aws lambda list-functions --region ap-southeast-1 > /dev/null 2>&1 && echo "Lambda OK" || echo "Lambda ERROR"

# 6. Complete
echo "[6/6] Rollback complete."
aws sns publish \
    --topic-arn arn:aws:sns:ap-southeast-1:$AWS_ACCOUNT_ID:regintel-ops-alerts \
    --message "RegIntel AI rollback complete. Environment: $ENVIRONMENT. Version: $PREVIOUS_VERSION. Please verify functionality."
```

### 7.3 Rollback Validation

After rollback, verify:

| Check | Method | Expected Result |
|-------|--------|----------------|
| Agent aliases point to previous version | `aws bedrock-agent list-agent-aliases` | Previous version number |
| Lambda functions running previous code | CloudWatch logs | Previous version entries |
| API Gateway responding correctly | Health check endpoint | 200 OK |
| No new errors in logs | CloudWatch Logs Insights | Error count = 0 |
| Users can log in | Cognito sign-in test | Authentication successful |

---

## Operational Runbook

### 8.1 Day-1 Operations (First Week Post-Go-Live)

| Time | Activity | Owner |
|------|----------|-------|
| 08:00 | Review overnight alerts; check CloudWatch dashboard | Operations |
| 09:00 | Daily standup with pilot users; gather feedback | Change Manager |
| 10:00 | Review guardrail interventions from previous day | ML Engineer |
| 12:00 | Midday health check; latency review | Operations |
| 14:00 | Incident review (if any); remediation tracking | Operations |
| 16:00 | End-of-day metrics summary; report to PMO | Operations |
| 17:00 | Handover notes for next shift | Operations |

### 8.2 Day-2 Operations (Steady State)

| Frequency | Activity | Owner |
|-----------|----------|-------|
| **Daily** | Review CloudWatch dashboard; check alerts | Operations |
| **Daily** | Review guardrail metrics; tune if needed | ML Engineer |
| **Daily** | Monitor case throughput and SLA compliance | Operations |
| **Weekly** | Review user feedback; track adoption | Change Manager |
| **Weekly** | Review model performance metrics | Data Science |
| **Weekly** | Security scan; vulnerability check | Security |
| **Bi-weekly** | Guardrail tuning session | ML + Compliance |
| **Monthly** | Model performance review; drift check | Data Science |
| **Monthly** | Cost review; optimization opportunities | FinOps |
| **Monthly** | Backup verification; DR replication check | DevOps |
| **Quarterly** | Governance Committee review | Governance |
| **Quarterly** | Penetration test | Security |
| **Quarterly** | Disaster recovery drill | DevOps |
| **Annually** | Full external audit | Internal Audit |
| **Annually** | Regulatory compliance assessment | Compliance |

### 8.3 Runbook: Common Operational Tasks

#### Task: Add New Regulatory Document to Knowledge Base

| Step | Action | Command/Method |
|------|--------|---------------|
| 1 | Upload document to S3 | `aws s3 cp new-policy.pdf s3://regintel-cimb-policy-documents-prod/regulations/bnm/` |
| 2 | Verify upload | `aws s3 ls s3://regintel-cimb-policy-documents-prod/regulations/bnm/` |
| 3 | Trigger ingestion sync | Bedrock Console > Knowledge Base > Sync |
| 4 | Monitor ingestion job | Bedrock Console > Data Source > Ingestion Jobs |
| 5 | Verify retrieval | Query Knowledge Base with test question |
| 6 | Document update | Log in change register |

#### Task: Approve Model Version Upgrade

| Step | Action | Responsible |
|------|--------|-------------|
| 1 | Data Science runs evaluation suite | Data Science |
| 2 | Compare results against baseline | Data Science |
| 3 | Security review of new model | Security |
| 4 | Governance Committee review | Governance Committee |
| 5 | Deploy to pre-production for UAT | DevOps |
| 6 | Business UAT sign-off | Business Owner |
| 7 | Schedule production deployment | DevOps |
| 8 | Deploy with monitoring | DevOps |
| 9 | Validate post-deployment | Operations |
| 10 | Document in model card | Data Science |

#### Task: Respond to Guardrail Alert

| Step | Action | Responsible |
|------|--------|-------------|
| 1 | Review CloudWatch alert details | Operations |
| 2 | Identify guardrail layer triggered | Operations |
| 3 | Review recent interventions | ML Engineer |
| 4 | Determine if false positive or genuine threat | ML + Compliance |
| 5 | If false positive: Tune guardrail threshold | ML Engineer |
| 6 | If genuine threat: Document; update guardrail | ML + Security |
| 7 | If attack pattern: Notify security; update threat model | Security |
| 8 | Log resolution in incident register | Operations |

#### Task: User Access Management

| Action | Method |
|--------|--------|
| **Add user** | Cognito Console > User Pool > Create User; Add to appropriate group |
| **Disable user** | Cognito Console > User Pool > Disable User; Revoke all sessions |
| **Reset password** | Cognito Console > User Pool > Reset Password; Send temporary password |
| **Change group** | Cognito Console > Groups > Remove from old; Add to new |
| **Audit user access** | DynamoDB query: `PK = AUDIT#YYYY-MM-DD`, filter by actor_id |

### 8.4 Contact Directory

| Role | Primary Contact | Escalation | Availability |
|------|----------------|------------|-------------|
| RegIntel Ops Lead | TBD | Engineering Lead | 24/7 (on-call) |
| ML Engineer | TBD | Data Science Lead | Business hours + on-call |
| DevOps Engineer | TBD | Platform Lead | 24/7 (on-call) |
| Compliance SME | TBD | Group CCO | Business hours |
| Security Engineer | TBD | CISO | 24/7 (on-call) |
| Change Manager | TBD | PMO | Business hours |
| AWS TAM | TBD | AWS Enterprise Support | 24/7 |

### 8.5 System Status Page

Maintain a internal status page with:

| Component | Status | Last Updated |
|-----------|--------|-------------|
| Bedrock Agents | [Green/Yellow/Red] | Timestamp |
| Knowledge Base | [Green/Yellow/Red] | Timestamp |
| DynamoDB | [Green/Yellow/Red] | Timestamp |
| Lambda Functions | [Green/Yellow/Red] | Timestamp |
| API Gateway | [Green/Yellow/Red] | Timestamp |
| OpenSearch | [Green/Yellow/Red] | Timestamp |
| Cognito | [Green/Yellow/Red] | Timestamp |
| Overall System | [Green/Yellow/Red] | Timestamp |

---

## Appendix A: GLOE Lifecycle Summary

```
PHASE 1: DEVELOPMENT          PHASE 2: PRE-PRODUCTION
[8-10 weeks]                  [4-6 weeks]
  |                               |
  |-- Architecture               |-- Environment provisioning
  |-- Agent development          |-- UAT execution
  |-- Tool implementation        |-- Security testing
  |-- Initial testing            |-- Performance testing
  |-- Documentation              |-- DR testing
  |                               |-- Training delivery
  |                               |-- Go/No-Go decision
  v                               v
  +-----------QUALITY GATES---------+
  | QG1: Code complete              |
  | QG2: Integration complete       |
  | QG3: UAT entry                  |
  | QG4: UAT exit                   |
  | QG5: Security approval          |
  | QG6: Go/No-Go                   |
  +---------------------------------+
                  |
                  v
PHASE 3: PRODUCTION           PHASE 4: CONTINUOUS IMPROVEMENT
[Ongoing]                     [Ongoing]
  |                               |
  |-- Phased rollout             |-- User feedback collection
  |-- Monitoring                 |-- Regulatory update monitoring
  |-- Hypercare                  |-- Model performance optimization
  |-- Incident management        |-- Feature enhancement
  |-- BAU operations             |-- Guardrail tuning
  |                               |-- Quarterly reviews
  v                               v
  +----------QUALITY GATES----------+
  | QG7: Pilot complete             |
  | QG8: Hypercare exit             |
  | QG9: Quarterly review           |
  +---------------------------------+
```

---

*This GLOE Lifecycle document ensures a structured, risk-managed approach to deploying and operating the RegIntel AI platform at CIMB Bank Berhad.*

**Document Version:** 1.0  
**Last Updated:** July 2025  
**Classification:** Internal - Technical Operations
