#!/bin/bash
set -e
cd "$(dirname "$0")/../terraform"
terraform init
terraform plan -var="environment=${1:-production}" -out=tfplan
terraform apply tfplan
