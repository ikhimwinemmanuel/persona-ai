
# PersonaAI


PersonaAI is a full-stack AI assistant that answers questions about my professional background, technical skills, experience, and projects.

Built with Next.js and FastAPI, the application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from my professional document knowledge base. The retrieval pipeline combines FAISS semantic search and BM25 keyword search using Reciprocal Rank Fusion (RRF). Amazon Titan Text Embeddings V2 generates embeddings, while Amazon Bedrock (Nova 2 Lite) generates responses grounded in the retrieved information.

The application also supports agentic tool calling through Amazon Bedrock (Nova 2 Lite). When a visitor submits a professional enquiry requiring my personal input, the model can request the `notify_owner` tool. The FastAPI backend validates and executes the request, sending a notification to Slack. Visitors can optionally share their email address for a personal follow-up.

Langfuse is integrated for end-to-end AI observability, capturing hybrid RAG retrieval, model inputs and outputs, token usage, execution latency and tool-calling outcomes. Email addresses are masked before traces are exported to Langfuse.

PersonaAI includes an offline evaluation pipeline covering retrieval performance, agentic tool-calling decisions and response quality using deterministic metrics and Claude Haiku 4.5 as an independent LLM judge.

Conversation history is stored in Amazon S3 using session IDs which aids memory.

The application is deployed on AWS, with the frontend hosted on Amazon S3 and delivered through CloudFront, and the FastAPI backend running on AWS Lambda behind API Gateway.

The AWS infrastructure is provisioned using Terraform, with remote state stored in Amazon S3. GitHub Actions automates code validation and deployment to AWS using OpenID Connect (OIDC) for secure authentication.

**Live Demo:** https://d2p51fync7zgnd.cloudfront.net 


## Walkthrough

### PersonaAI - RAG-Powered Assistant

![PersonaAI Demo](docs/demo/personaai-demo.gif)

### Agentic Tool Calling with Amazon Bedrock and Slack

![PersonaAI Tool Calling Demo](docs/demo/personaai-tool-calling-demo.gif)



## What the Application Does

Visitors can ask PersonaAI about my education, professional experience, technical skills, and software projects.

When a message is submitted:

1. FastAPI retrieves the conversation history associated with the session ID from Amazon S3.
2. Amazon Titan Text Embeddings V2 generates an embedding for the visitor's question.
3. The RAG pipeline retrieves relevant information using FAISS semantic search and BM25 keyword search, combining their rankings through Reciprocal Rank Fusion (RRF).
4. The retrieved context, conversation history, and user message are sent to Amazon Bedrock using the Converse API.
5. Amazon Nova 2 Lite generates a response grounded in the retrieved information, which is returned to the frontend and rendered using Markdown.
6. The updated conversation is saved to Amazon S3.


For professional enquiries requiring my personal input, PersonaAI uses agentic tool calling with Amazon Bedrock. Nova 2 Lite can request the `notify_owner` tool, which the FastAPI backend validates and executes to send Slack notifications. Amazon S3 provides duplicate notification protection within a session and notification window.


Visitors can also voluntarily share their email address for a personal follow-up. The backend validates the email and forwards it to Slack without storing the raw address in ordinary conversation history.

The application uses RAG to provide relevant context at inference time.


## AWS Architecture

![PersonaAI AWS Architecture](docs/architecture/personaai-architecture.drawio.png)

The Next.js frontend is exported as static files and hosted on Amazon S3. CloudFront delivers the website over HTTPS.

API Gateway forwards chat requests to AWS Lambda, where Mangum connects the Lambda execution environment to FastAPI.


The backend handles AI requests using a hybrid RAG pipeline that combines FAISS semantic search and BM25 keyword retrieval. The knowledge index is packaged with the AWS Lambda deployment, while Amazon Bedrock provides embeddings and response generation.

Agentic tool calling is implemented using Amazon Bedrock's native Converse API tool-use capability. When the model requests the `notify_owner` tool, FastAPI processes the request and sends a Slack notification. Amazon S3 stores conversation histories and supports duplicate notification protection.

Conversation histories are stored in a separate, private Amazon S3 bucket.


### Infrastructure as Code

The AWS development environment is provisioned and managed using Terraform. This includes AWS Lambda, API Gateway, Amazon S3, CloudFront, and the required IAM roles and policies.

Terraform state is stored remotely in a private S3 bucket with encryption and state locking enabled, allowing infrastructure changes to be tracked and managed consistently.

## AWS Deployment Screenshots

The following screenshots show the AWS infrastructure used to deploy PersonaAI.

### Amazon CloudFront
![CloudFront Distribution](docs/screenshots/aws/cloudfront-distribution.png)

### Amazon S3
![S3 Frontend Hosting](docs/screenshots/aws/s3-frontend.png)

### Amazon API Gateway
![API Gateway Routes](docs/screenshots/aws/api-gateway.png)

### AWS Lambda
![Lambda Function](docs/screenshots/aws/lambda-function.png)

## AI Observability

PersonaAI uses Langfuse to monitor the AI workflow, including hybrid RAG retrieval, Amazon Bedrock generation and agentic tool execution.

### End-to-End Workflow Tracing

Langfuse captures retrieved document chunks, retrieval scores, model inputs and outputs, token usage, execution latency and Slack notification outcomes.

![Langfuse Workflow](docs/screenshots/langfuse/langfuse-workflow.png)

### Email Masking

Email addresses are automatically masked before traces are exported to Langfuse, preserving input and output visibility without exposing email addresses in the recorded traces.

![Langfuse Email Masking](docs/screenshots/langfuse/langfuse-email-masking.png)


## AI Evaluation

PersonaAI includes an offline evaluation pipeline covering retrieval
performance, tool-calling decisions and generated response quality.

A labelled dataset of 15 evaluation cases provides a consistent
benchmark for measuring system behaviour.

### Retrieval Evaluation

FAISS, BM25 and hybrid retrieval were evaluated across 8 factual
questions using Recall@5 and Mean Reciprocal Rank (MRR@5).

| Retrieval method | Recall@5 | MRR@5 |
|------------------|----------|-------|
| FAISS            | 0.812    | 0.792 |
| BM25             | 1.000    | 0.938 |
| Hybrid (RRF)     | 1.000    | 0.854 |

Hybrid retrieval recovered all labelled relevant chunks within the top
five results, while BM25 achieved the highest ranking performance
on this dataset.

[View retrieval evaluation report](docs/evaluation/retrieval.md)

### Agentic Tool-Calling Evaluation

The notification decision workflow was evaluated across 15 cases
using dry-run execution to prevent real Slack notifications.

| Metric            | Result |
|-------------------|--------|
| Decision accuracy | 100%   |
| Precision         | 100%   |
| Recall            | 100%   |
| Validated cases   | 15/15  |
| False positives   | 0      |
| False negatives   | 0      |

[View tool-calling evaluation report](docs/evaluation/tool-calling.md)

### LLM-as-a-Judge Evaluation

Claude Haiku 4.5 independently evaluated 11 responses generated by
Amazon Nova 2 Lite through Amazon Bedrock.

| Metric              | Result | Cases |
|---------------------|--------|-------|
| Correctness         | 100%   | 8     |
| Faithfulness        | 100%   | 8     |
| Completeness        | 100%   | 8     |
| Relevance           | 100%   | 8     |
| Refusal correctness | 100%   | 3     |

The automated judge identified 20 factual claims, with zero classified
as unsupported. A negative control test confirmed that the judge could
detect a deliberately introduced factual error.

These results represent a small, domain-specific evaluation dataset
and do not establish guaranteed production accuracy.

[View answer quality evaluation report](docs/evaluation/answer-quality.md)

[View evaluation dataset](backend/evaluation/dataset.json)

## Tech Stack

| Component                            | Technologies                                                       |
|--------------------------------------|--------------------------------------------------------------------|
| Frontend                             | Next.js, React, TypeScript, Tailwind CSS, React Markdown           |
| Backend                              | Python, FastAPI, Pydantic, Mangum                                  |
| AI                                   | Amazon Bedrock (Nova 2 Lite),Titan Text Embeddings V2, boto3       |
| Retrieval                            | FAISS, BM25, Reciprocal Rank Fusion (RRF)                          |
| AI Evaluation                        | Python, pytest, Claude Haiku 4.5 (LLM-as-a-judge), Recall@K, MRR@K |
| Agentic Tool Calling & Notifications | Amazon Bedrock Converse API, Python, Slack incoming Webhooks       |
| AI Observability & Monitoring        |Langfuse                                                            |
| Cloud                                | AWS Lambda, API Gateway, Amazon S3, CloudFront                     |
| Infrastructure as Code (iac)         | Terraform, S3 remote state                                         |
| CI/CD                                | GitHub Actions, AWS OIDC                                           |
| Development & Packaging              | Docker, uv, Git, GitHub                                            |

## Deployment and Testing

The FastAPI backend is packaged using Docker to install Linux-compatible Python dependencies before deployment to AWS Lambda.


### CI/CD Pipeline

GitHub Actions runs automated checks for Terraform configuration, Next.js production builds, and Python backend validation on pull requests targeting the main branch.

A separate deployment workflow uses AWS OIDC authentication to securely update the Lambda backend, deploy the frontend to Amazon S3, and invalidate the CloudFront cache.

After deployment, an automated smoke test checks the API health endpoint to verify that the deployed backend is responding.


The following functionality has been tested:

- FastAPI `/health` and `/chat` endpoints running on AWS Lambda.
- API Gateway integration with the Lambda backend.
- Reading and writing session-based conversation histories in Amazon S3.
- Next.js production build and static deployment to Amazon S3.
- Chat functionality through the CloudFront-hosted frontend.
- Local and mocked S3 conversation-storage tests.
- Hybrid RAG retrieval using FAISS and BM25.
- Agentic tool-calling workflow using Amazon Bedrock Converse API.
- Successful Slack notification delivery from the deployed AWS Lambda.
- S3-based duplicate notification protection.
- Optional visitor email forwarding after explicit consent.
- Contact-submission privacy verification using simulated conversation storage, ensuring the raw email is not saved in
conversation history or sent to Bedrock.
- End-to-end Langfuse tracing.
- Model input and output capture, token usage and execution latency.
- Agentic tool execution tracing and notification outcome verification.
- Email masking verification before trace export.
- Retrieval evaluation using Recall@5 and Mean Reciprocal Rank (MRR@5).
- Tool-calling evaluation using accuracy, precision, recall and confusion matrix analysis.
- LLM-as-a-judge evaluation of response correctness, faithfulness, completeness, relevance and refusal correctness.
- Unit tests for judge output validation, evidence citation validation and deterministic metric calculations.
- Negative-control testing to verify factual error detection by the LLM judge.


The application supports local JSON conversation storage for development and Amazon S3 storage when deployed to AWS.



## Project Structure

```text

PersonaAI/
├── .github/
│   └── workflows/
│       ├── aws-auth-test.yml
│       ├── ci.yml
│       └── deploy-dev.yml
├── backend/
│   ├── data/
│   │   ├── Emmanuel_Resume.pdf
│   │   ├── facts.json
│   │   ├── style.txt
│   │   └── summary.txt
│   ├── evaluation/
│   │   ├── answer_metrics.py
│   │   ├── calibrate_judge.py
│   │   ├── collect_responses.py
│   │   ├── dataset.json
│   │   ├── evaluate_answers.py
│   │   ├── evaluate_retrieval.py
│   │   ├── evaluate_tools.py
│   │   ├── judge.py
│   │   ├── judge_prompt.py
│   │   ├── judge_validation.py
│   │   ├── metrics.py
│   │   ├── summarize_answers.py
│   │   └── validate_dataset.py
│   ├── index/
│   │   ├── chunks.json
│   │   └── index.faiss
│   ├── tests/
│   │   ├── test_answer_metrics.py
│   │   ├── test_bm25.py
│   │   ├── test_context.py
│   │   ├── test_embeddings.py
│   │   ├── test_evaluation_metrics.py
│   │   ├── test_faiss.py
│   │   ├── test_hybrid.py
│   │   ├── test_judge_validation.py
│   │   ├── test_notification_guard.py
│   │   ├── test_rag_pipeline.py
│   │   ├── test_retrieval.py
│   │   ├── test_server_rag.py
│   │   ├── test_slack_client.py
│   │   ├── test_storage.py
│   │   ├── test_tool_handler.py
│   │   └── test_tools.py
│   ├── .python-version
│   ├── bm25.py
│   ├── build_index.py
│   ├── context.py
│   ├── deploy.py
│   ├── embeddings.py
│   ├── hybrid.py
│   ├── lambda_handler.py
│   ├── me.txt
│   ├── notification_guard.py
│   ├── observability.py
│   ├── pyproject.toml
│   ├── rag_pipeline.py
│   ├── requirements-lambda.txt
│   ├── requirements.txt
│   ├── resources.py
│   ├── retrieval.py
│   ├── server.py
│   ├── slack_client.py
│   ├── tool_handler.py
│   ├── tools.py
│   └── uv.lock
├── frontend/
│   ├── app/
│   │   ├── favicon.ico
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   └── twin.tsx
│   ├── public/
│   │   ├── file.svg
│   │   ├── globe.svg
│   │   ├── next.svg
│   │   ├── vercel.svg
│   │   └── window.svg
│   ├── .gitignore
│   ├── AGENTS.md
│   ├── README.md
│   ├── eslint.config.mjs
│   ├── next.config.ts
│   ├── package-lock.json
│   ├── package.json
│   ├── postcss.config.mjs
│   └── tsconfig.json
├── terraform/
│   ├── .terraform.lock.hcl
│   ├── backend.tf
│   ├── deployment_artifacts.tf
│   ├── github_actions_deployment.tf
│   ├── main.tf
│   ├── notification_guard.tf
│   ├── outputs.tf
│   ├── variables.tf
│   └── versions.tf
├── scripts/
│   └── deploy.ps1
├── docs/
│   ├── architecture/
│   │   └── personaai-architecture.drawio.png
│   ├── demo/
│   │   ├── personaai-demo.gif
│   │   └── personaai-tool-calling-demo.gif
│   ├── evaluation/
│   │   ├── answer-quality.md
│   │   ├── retrieval.md
│   │   └── tool-calling.md
│   ├── infrastructure/
│   │   └── terraform.md
│   └── screenshots/
│       ├── aws/
│       │   ├── api-gateway.png
│       │   ├── cloudfront-distribution.png
│       │   ├── lambda-function.png
│       │   ├── personaai-infracost-cost-terraform-estimate.png
│       │   └── s3-frontend.png
│       ├── evaluation/
│       │   ├── answer-evaluation.png
│       │   ├── retrieval-evaluation.png
│       │   └── tool-evaluation.png
│       └── langfuse/
│           ├── langfuse-email-masking.png
│           └── langfuse-workflow.png
├── .gitignore
└── README.md

```



## Local Development

**Prerequisites:** Python 3.12, Node.js, npm, uv, AWS CLI, and configured AWS credentials with permission to invoke Amazon Bedrock.

### Backend

Create a `.env` file inside `backend/`:

```env

DEFAULT_AWS_REGION=us-east-1
BEDROCK_MODEL_ID=global.amazon.nova-2-lite-v1:0
USE_S3=false
CORS_ORIGINS=http://localhost:3000

# Slack notifications
ENABLE_SLACK_NOTIFICATIONS=false
SLACK_WEBHOOK_URL=your_slack_webhook_url_here

# S3 notification deduplication
S3_REGION=ap-southeast-2
S3_BUCKET=your_s3_bucket_name_here

# Langfuse observability
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key
LANGFUSE_SECRET_KEY=your_langfuse_secret_key
LANGFUSE_BASE_URL=https://jp.cloud.langfuse.com

```

From the `backend/` directory:

```bash
uv sync
uv run uvicorn server:app --reload
```

The API runs at `http://localhost:8000`.

### Frontend

From the `frontend/` directory:

```bash
npm install
npm run dev
```

Open http://localhost:3000.

**Note:** The frontend API endpoint is configured using the `NEXT_PUBLIC_API_URL` environment variable. For local development, set this variable to `http://localhost:8000` in `frontend/.env.local` before starting the Next.js application.


## Current Limitations

- Conversation sessions are identified using session IDs rather than authenticated user accounts.
- The public API uses API Gateway request throttling to limit traffic. However, stronger abuse protection, authentication, and usage quotas would be necessary for a production application serving many users.
- Conversation history is supplied to the model without automatic summarisation or context-window management.


