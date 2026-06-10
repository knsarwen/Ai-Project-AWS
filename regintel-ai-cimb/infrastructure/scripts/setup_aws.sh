#!/bin/bash
REGION=${1:-ap-southeast-1}
aws s3 mb s3://regintel-terraform-state --region $REGION 2>/dev/null || true
aws dynamodb create-table --table-name regintel-terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --region $REGION 2>/dev/null || true
echo "Setup complete"
