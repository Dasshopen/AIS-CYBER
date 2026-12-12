# AWS deployment with Terraform

This directory deploys the Aegis Docker lab on one secured Ubuntu EC2 instance in AWS. GitHub stores the source code, but it does not deploy the infrastructure automatically: the operator authenticates to AWS and runs Terraform locally.

## Architecture and security

Terraform creates:

- one VPC and one subnet in `eu-north-1`;
- one `t3.small` Ubuntu 24.04 EC2 instance;
- one encrypted 25 GiB gp3 root volume;
- one security group with no inbound rule;
- one IAM instance role for AWS Systems Manager;
- two CloudWatch alarms for CPU usage and EC2 status checks.

The instance has a public address only for outbound package, Git and container-image downloads. SSH, the corporate portal and Grafana are not exposed to the Internet. Administration and local port forwarding use AWS Systems Manager Session Manager. IMDSv2 is required.

The default bootstrap clones the public `main` branch of this repository into `/opt/aegis`, installs Docker, starts the ten services and runs the Aegis verification command.

## What runs inside EC2

Terraform creates one EC2 virtual machine; it does not create one AWS service per application component. The deployment has three distinct layers:

1. **AWS perimeter**: VPC, subnet, routing, security group, IAM role, encrypted EBS volume and CloudWatch alarms.
2. **EC2 host**: one Ubuntu 24.04 virtual machine administered through Systems Manager.
3. **Docker lab**: Docker Compose runs the complete Aegis platform inside that EC2 instance.

The Docker layer contains ten containers:

- `ais-firewall`: filtering between the Docker network segments;
- `ais-dmz-web`: Nginx corporate portal in the simulated DMZ;
- `ais-internal-app`: internal Flask application;
- `ais-database`: PostgreSQL database;
- `ais-audit-workstation`: restricted audit workstation;
- `ais-blackbox`: application availability probes;
- `ais-prometheus`: metrics collection;
- `ais-loki`: log storage;
- `ais-alloy`: log collection and forwarding;
- `ais-grafana`: monitoring dashboards.

The segmentation implemented by the Docker Compose networks remains active inside EC2. The AWS security group provides an additional external perimeter: it has no inbound rule. The portal and Grafana bind only to the EC2 loopback interface and are reached from the operator workstation through authenticated SSM tunnels.

```mermaid
flowchart TD
    U["Operator workstation"] -->|"AWS SSM tunnel"| E["Ubuntu EC2 instance"]
    E --> D["Docker Compose"]
    D --> S["Segmented Aegis networks"]
    S --> A["Application and database"]
    S --> M["Monitoring and audit"]
```

## Prerequisites

Use a Linux or WSL2 terminal with:

- an AWS account allowed to create EC2, VPC, IAM and CloudWatch resources;
- AWS CLI v2.32 or later;
- Terraform `1.17.x`;
- the AWS Session Manager plugin;
- Git.

This configuration is intentionally restricted to `eu-north-1` and `t3.small`, which are the values validated for this project. Free-tier eligibility and prices depend on the AWS account and may change. Check the AWS Billing console before deployment.

Verify the local tools:

```bash
aws --version
terraform version
session-manager-plugin --version
git --version
```

## 1. Clone the repository

```bash
git clone https://github.com/Dasshopen/AIS-CYBER.git
cd AIS-CYBER/cloud/terraform
```

## 2. Authenticate to AWS

Create or refresh the named profile used by this project:

```bash
aws login --profile aegis
```

When AWS asks for a Region, select:

```text
eu-north-1
```

Confirm the authenticated identity without displaying credentials:

```bash
aws sts get-caller-identity --profile aegis
```

Do not copy the returned account number or ARN into the repository. Temporary credentials remain in the AWS CLI cache and must never be committed.

If the account uses IAM Identity Center instead of `aws login`, configure an equivalent profile named `aegis` and verify it with the same `sts get-caller-identity` command.

## 3. Initialize and validate Terraform

Initialize the working directory and download the provider version recorded in `.terraform.lock.hcl`:

```bash
terraform init
```

Check the Terraform syntax:

```bash
terraform validate
```

Expected result:

```text
Success! The configuration is valid.
```

## 4. Review the execution plan

Create a saved plan using the `aegis` AWS profile:

```bash
AWS_PROFILE=aegis terraform plan -out=aegis.tfplan
```

For a first deployment, review the summary before continuing. The validated configuration creates 17 resources:

```text
Plan: 17 to add, 0 to change, 0 to destroy.
```

Stop if Terraform proposes unexpected resources, another Region or destructive changes.

The plan file can contain infrastructure data. Do not publish it. Remove it locally after the deployment if it is no longer needed.

## 5. Deploy the infrastructure

Apply exactly the reviewed plan:

```bash
AWS_PROFILE=aegis terraform apply aegis.tfplan
```

Terraform prints the EC2 identifier, private address and three Session Manager commands. Display them again at any time with:

```bash
terraform output
```

The EC2 resource can be ready before the operating-system bootstrap has finished. The first boot installs packages, creates swap space, clones the repository, builds the images and starts the containers. This normally takes several minutes.

## 6. Wait for Systems Manager

Store the instance identifier returned by Terraform:

```bash
TASK_INSTANCE_ID="$(terraform output -raw instance_id)"
```

Check whether the instance is managed by Systems Manager:

```bash
aws ssm describe-instance-information \
  --profile aegis \
  --region eu-north-1 \
  --filters "Key=InstanceIds,Values=${TASK_INSTANCE_ID}" \
  --query "InstanceInformationList[0].{Status:PingStatus,Platform:PlatformName,Version:PlatformVersion}" \
  --output table
```

Continue when the status is `Online`.

The same information is available in the AWS console under **Systems Manager > Fleet Manager > Managed nodes**.

## 7. Validate the bootstrap and containers

Display the generated shell command:

```bash
terraform output -raw ssm_shell_command
```

Copy and run the displayed command. Inside the EC2 session, wait for cloud-init:

```bash
sudo cloud-init status --wait --long
```

The final status must be `done` with no error. Check the Aegis completion marker:

```bash
sudo test -f /var/lib/aegis-bootstrap.complete && echo "AEGIS_BOOTSTRAP_COMPLETE"
```

Inspect the containers:

```bash
cd /opt/aegis
sudo docker compose ps
```

Run the project verification:

```bash
sudo python3 tool/aisctl.py verify
```

Expected final result:

```text
Total checks : 24
Passed       : 24
Failed       : 0
[PASS] All checks successful
```

If the application probes fail immediately after startup, wait one minute and run the verification once more. If cloud-init reports an error, inspect the bootstrap log:

```bash
sudo tail -n 100 /var/log/aegis-bootstrap.log
```

Leave the EC2 session with:

```bash
exit
```

## 8. Access the portal and Grafana

No application port is publicly exposed. Open a dedicated local terminal and display the required tunnel command.

Corporate portal:

```bash
terraform output -raw portal_tunnel_command
```

Copy and run the displayed command, leave it open, then browse to:

```text
http://127.0.0.1:8080/
```

Grafana:

```bash
terraform output -raw grafana_tunnel_command
```

Copy and run the displayed command in another terminal, leave it open, then browse to:

```text
http://127.0.0.1:3000/
```

The Grafana username is `ais_admin`. Retrieve the generated password only from the EC2 session; do not copy it into GitHub:

```bash
sudo sed -n 's/^GRAFANA_ADMIN_PASSWORD=//p' /opt/aegis/.env
```

If ports 8080 or 3000 are already used by the local Aegis deployment, edit only `localPortNumber` in the displayed tunnel command, for example to 18080 or 13000, and use that local port in the browser.

Stop a tunnel with `Ctrl+C`.

## 9. Check Terraform drift

After validation, compare the real AWS resources with the code:

```bash
AWS_PROFILE=aegis terraform plan -detailed-exitcode
```

Expected result:

```text
No changes. Your infrastructure matches the configuration.
```

The expected exit code is `0`:

```bash
echo $?
```

## 10. Inspect the deployment in the AWS console

The main controls can also be performed without memorizing the AWS CLI evidence commands:

- **EC2 > Instances**: instance state, type and status checks;
- **EC2 > Security Groups**: zero inbound rule and the restricted outbound rules;
- **EC2 > Elastic Block Store > Volumes**: encrypted 25 GiB gp3 root volume;
- **Systems Manager > Fleet Manager**: managed-node connectivity and browser shell;
- **CloudWatch > Alarms**: CPU and EC2 status-check alarms.

The console does not replace Terraform. Terraform remains the source of truth used to create, compare and destroy the infrastructure.

## 11. Destroy the deployment

Do not leave the lab running unnecessarily. From the same `cloud/terraform` directory and with the same local Terraform state, review the destruction plan:

```bash
AWS_PROFILE=aegis terraform plan -destroy
```

Then destroy the resources managed by Terraform:

```bash
AWS_PROFILE=aegis terraform destroy
```

Review the proposed resources and type `yes` only when the target is this Aegis deployment.

Confirm that the Terraform state contains no remaining managed resource:

```bash
terraform state list
```

No output is expected. Do not run a normal `terraform plan` unless you intend to deploy again: after a successful destruction, it will correctly propose creating the infrastructure again.

Terraform does not delete manually created EBS snapshots or volumes that are outside its state. If a manual backup or restore test was performed, remove those resources separately from **EC2 > Elastic Block Store > Volumes/Snapshots** after confirming their identifiers.

Optionally close the local AWS login session:

```bash
aws logout --profile aegis
```

## State and secrets

- Never commit `.terraform/`, `*.tfstate`, `*.tfvars`, saved plan files, `.env` files or AWS credentials.
- Keep the local Terraform state until the deployment has been destroyed; Terraform uses it to identify the resources it manages.
- The default repository URL is public. A private fork requires a separate secure authentication method for the EC2 bootstrap and is not covered by this configuration.
- To deploy a different public fork or branch, pass reviewed values with `-var='repository_url=...'` and `-var='repository_ref=...'` when creating the Terraform plan. Applying the saved plan then uses those recorded values.

## Official documentation

- [AWS CLI local sign-in](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html)
- [AWS Session Manager plugin installation](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html)
- [Terraform CLI workflow](https://developer.hashicorp.com/terraform/cli/run)
