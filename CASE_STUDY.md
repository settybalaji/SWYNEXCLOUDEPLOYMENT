# Final Cloud Deployment: Case Study

**Author:** R Balaji Setty  
**Project:** Containerised Flask web service on AWS, provisioned with Terraform, deployed through GitHub Actions, monitored with CloudWatch.

## 1. Objective
Deploy a small production-style web application to the cloud end to end: infrastructure as code, containerisation, automated CI/CD, monitoring and alerting, security basics, and a written record of what was learned.

## 2. Architecture
Diagram source: `docs/architecture.mmd` (renders on GitHub as Mermaid).

```mermaid
flowchart LR
  U[User Browser] -->|HTTP 80| SG{Security Group}
  subgraph AWS[AWS ap-south-1]
    subgraph VPC[VPC 10.0.0.0/16]
      SG --> EC2[EC2 t3.micro Ubuntu]
      subgraph EC2
        N[Nginx] --> A[Flask + Gunicorn in Docker]
      end
    end
    EC2 -.metrics.-> CW[CloudWatch]
    CW -->|alarm| SNS[SNS email]
    IAM[IAM role] -.-> EC2
  end
  Dev[Developer] -->|git push| GH[GitHub Actions]
  GH -->|test then SSH deploy| EC2
```

| Layer | Choice | Reason |
|---|---|---|
| Network | Custom VPC, public subnet, internet gateway | Full control; mirrors real setups |
| Compute | EC2 t3.micro, Ubuntu 22.04 | Free-tier friendly, simple to reason about |
| Runtime | Docker Compose: Nginx reverse proxy + Gunicorn/Flask | Reproducible; Nginx handles edge, app stays private in the Docker network |
| IaC | Terraform | Repeatable, reviewable, destroyable |
| CI/CD | GitHub Actions | Test on every push, deploy only if tests pass |
| Monitoring | CloudWatch alarms + SNS email, `/health` and `/metrics` endpoints | Cheap and native |
| Security | SG allows 80 to all, 22 only from my IP; IAM role instead of access keys; non-root container user | Least privilege |

## 3. Deployment Steps
1. Prerequisites: AWS account, AWS CLI configured (`aws configure`), Terraform, an EC2 key pair, this repo pushed to GitHub.
2. Run locally first: `docker compose up --build` then open http://localhost/health.
3. Provision:
   ```bash
   cd terraform
   terraform init
   terraform apply -var key_name=<key> -var my_ip_cidr=<ip>/32 \
     -var repo_url=<github-url> -var alert_email=<email>
   ```
4. Terraform prints `live_url`. The instance bootstraps itself via `user_data.sh` (installs Docker, clones the repo, runs Compose).
5. Confirm the SNS email subscription from your inbox.
6. Add GitHub secrets `EC2_HOST` (public IP) and `EC2_SSH_KEY` (private key contents). Every push to `main` now runs tests and redeploys.
7. Tear down when finished to avoid charges: `terraform destroy`.

## 4. CI/CD Pipeline
`test` job installs dependencies and runs pytest. `deploy` job (only if tests pass) SSHes to the instance, pulls, rebuilds, and runs `curl -f /health` as a smoke test; a failing check fails the pipeline.

## 5. Monitoring Notes
- **Application:** `/health` (status, version, uptime) and `/metrics` (request count, uptime). Gunicorn and Flask log to stdout, readable with `docker compose logs -f`.
- **Infrastructure alarms:** CPU above 80% for 10 minutes; EC2 status check failed for 2 minutes. Both notify through SNS email.
- **Container health:** Docker `HEALTHCHECK` plus `restart: always` recovers crashed containers.
- **Checks to run after deploy:** `curl http://<ip>/health`, review CloudWatch CPU graph, confirm alarm state is OK.
- **Possible next step:** install the CloudWatch agent for memory and disk metrics (the IAM policy for it is already attached), and add an external uptime monitor.

## 6. Security Notes
SSH restricted to one IP; no hard-coded credentials; `.pem` and Terraform state git-ignored; app runs as a non-root user. Known gap: HTTP only (no TLS).

## 7. Lessons Learned
1. **Infrastructure as code pays off immediately.** Rebuilding the whole stack took minutes and teardown was one command, which also kept costs near zero.
2. **Test locally with the same containers.** Most bugs (ports, proxy config) appeared in Docker Compose before any cloud spend.
3. **Security groups are the first thing to check** when a deployment cannot be reached.
4. **Alarms are only useful if someone receives them.** The SNS subscription needs email confirmation, which is easy to miss.
5. **Smoke tests in the pipeline** catch bad deploys that unit tests do not.
6. **Cost awareness:** stop or destroy resources after demos; set an AWS budget alert.
7. **Improvements next:** HTTPS with a domain and Let's Encrypt or an ALB with ACM; move to ECS/EKS or an Auto Scaling group for high availability; store secrets in SSM Parameter Store; push images to ECR instead of building on the server.

## 8. Submission Links
- Documentation URL: _paste your GitHub repo or GitHub Pages URL here_
- Live URL: _paste the `live_url` Terraform output here_
