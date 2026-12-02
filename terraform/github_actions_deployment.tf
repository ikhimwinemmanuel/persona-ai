
# Allow GitHub Actions to upload Lambda deployment packages
resource "aws_iam_role_policy" "github_actions_deployment_artifacts" {
  name = "PersonaAI-Lambda-Artifact-Upload"
  role = "PersonaAI-GitHubActions-Deploy"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Sid    = "ManageLambdaDeploymentArtifacts"
        Effect = "Allow"

        Action = [
          "s3:PutObject",
          "s3:GetObject",
          "s3:AbortMultipartUpload"
        ]

        Resource = "${aws_s3_bucket.deployment_artifacts.arn}/lambda/*"
      }
    ]
  })
}
