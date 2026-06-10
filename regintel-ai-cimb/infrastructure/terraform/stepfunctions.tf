resource "aws_sfn_state_machine" "compliance_workflow" {
  name = "${var.project_name}-compliance-workflow"
  role_arn = aws_iam_role.lambda_role.arn
  definition = jsonencode({
    Comment = "Compliance Workflow"
    StartAt = "Triage"
    States = {
      Triage = { Type = "Task" Resource = "arn:aws:lambda:*:*:function:${var.project_name}-coordinator" Next = "Decision" }
      Decision = { Type = "Choice" Choices = [
        { Variable = "$.risk_score" NumericGreaterThanEquals = 0.7 Next = "HumanReview" }
        { Variable = "$.risk_score" NumericLessThan = 0.7 Next = "AutoProcess" }
      ]}
      HumanReview = { Type = "Task" Resource = "arn:aws:states:::aws-sdk:sns:publish" Next = "WaitApproval" }
      WaitApproval = { Type = "Wait" Seconds = 86400 Next = "CheckApproval" }
      CheckApproval = { Type = "Choice" Choices = [{ Variable = "$.approved" BooleanEquals = true Next = "AutoProcess" }] Default = "Escalate" }
      AutoProcess = { Type = "Task" Resource = "arn:aws:lambda:*:*:function:${var.project_name}-coordinator" End = true }
      Escalate = { Type = "Task" Resource = "arn:aws:states:::sns:publish" End = true }
    }
  })
}
