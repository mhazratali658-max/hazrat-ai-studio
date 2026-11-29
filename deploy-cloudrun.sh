#!/usr/bin/env sh
set -eu
if [ -z "${GOOGLE_CLOUD_PROJECT:-}" ]; then
  echo 'Set GOOGLE_CLOUD_PROJECT first: export GOOGLE_CLOUD_PROJECT=your-project-id' >&2
  exit 1
fi
gcloud config set project "$GOOGLE_CLOUD_PROJECT"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
# Deploys the app. Add provider secrets separately in Cloud Run > Edit & deploy new revision > Variables & Secrets.
gcloud run deploy hazrat-ai-studio --source . --region "${CLOUD_RUN_REGION:-asia-south1}" --allow-unauthenticated --port 8080 --memory 1Gi --cpu 1 --timeout 900
