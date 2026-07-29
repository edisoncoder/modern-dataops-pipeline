# Modern DataOps Pipeline

A production-grade, containerized data ingestion pipeline designed with modern DataOps principles. This project demonstrates automated data ingestion, transformation, quality assurance (CI/CD), and Infrastructure as Code (IaC) targeting AWS.

## Architecture Overview

The pipeline automatically fetches real-time weather metrics from Valencia, Spain, processes the payload using Pandas, and loads it incrementally into a PostgreSQL database.

```mermaid
graph TD
    API[Open-Meteo API] -->|JSON Payload| App[Python Ingestion App]
    App -->|Data Cleaning & Transformation| Pandas[Pandas DataFrame]
    Pandas -->|Incremental Load ACID| DB[(PostgreSQL Database)]
    
    subgraph Quality & Automation        
        GH[GitHub Actions] -->|Runs Pytest| App        
        GH -->|Validates Docker Build| Docker[Docker Multi-stage]    
    end
    
    subgraph Cloud Infrastructure IaC           
        TF[Terraform] -->|Provisions| AWS[AWS ECS Fargate & ECR]    
    end
```

## Key Engineering Highlights

- **Multi-stage Docker Builds:** Optimized image size and security by separating the build environment from the final execution runner.
- **Automated Testing (CI/CD):** Integrated GitHub Actions to spin up a temporary PostgreSQL service container, run Pytest suites, and block builds on integration failures.
- **Infrastructure as Code (IaC):** Defined the entire AWS cloud topology (ECR, ECS Fargate, IAM Roles) using Terraform for reproducible deployments.
- **Data Governance & Resilience:** Implemented database healthchecks on orchestration and ACID-compliant incremental loading to prevent data loss.

## Tech Stack

- **Language:** Python 3.11
- **Data Processing:** Pandas, SQLAlchemy
- **Database:** PostgreSQL 15
- **Orchestration & Containerization:** Docker, Docker Compose
- **CI/CD:** GitHub Actions, Pytest
- **IaC:** Terraform
- **Cloud Provider:** AWS (ECR, ECS Fargate)

## Getting Started (Local Execution)

### Prerequisites

- Docker and Docker Desktop installed.

### Run the Pipeline

To spin up the database and the Python application automatically, run:

```bash
docker compose up --build
```

The application will start fetching data every 10 minutes. You can inspect the logs directly in your terminal.

### Running Tests

To execute the automated test suite locally:

```bash
#Install dependencies
pip install -r app/requirements.txt

#Run Pytest
pytest tests/
```

## Cloud Deployment (Terraform)

To initialize and plan the AWS infrastructure:

```bash
cd terraform
terraform init
terraform plan
```

