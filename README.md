# Hazrat AI Studio v4 — deployment-ready integration package

Mobile-first PWA workspace for Android browsers and desktop. Includes documentary planning, scene prompts, device speech preview, SRT/JSON export, server project storage, Veo adapter and generic hosted Wan 2.1 adapter.

## Run locally
1. Install Node.js 22+.
2. Extract this ZIP and open the project folder in a terminal.
3. Run `npm install`.
4. Copy `.env.example` to `.env` and fill only the provider settings you have.
5. Run `npm start` and open `http://localhost:3000`.

## Install on Android
Host the app over HTTPS, open its website in Chrome, use the browser menu, then choose **Install app** or **Add to Home screen**. It is a PWA; this package does not contain a signed APK.

## Deploy to Google Cloud Run
1. Install Google Cloud CLI and sign in: `gcloud auth login`.
2. Set project: `export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID`.
3. From this folder run `./deploy-cloudrun.sh` (optionally set `CLOUD_RUN_REGION`).
4. In Cloud Run, open the service and add provider credentials under **Edit & deploy new revision → Variables & Secrets**. Prefer Secret Manager for API keys. Attach a service account with Vertex AI and bucket permissions for Veo.
5. Set `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `VEO_MODEL`, `GCS_OUTPUT_URI`, `WAN21_API_URL`, and `WAN21_API_KEY` as applicable. Do not put secrets in frontend code or commit `.env`.

Cloud Run deploy-from-source uses the included Dockerfile. The service currently permits unauthenticated access for a public demo. Before real public use, add user authentication, quotas/rate limits, persistent database/job queue, and private media access; otherwise public users could consume your paid generation quota.

## Google Veo
- Enable Vertex AI and billing in the Google Cloud project; create a Cloud Storage bucket.
- For local development use Application Default Credentials (`gcloud auth application-default login`). In Cloud Run, attach a service identity with required permissions instead of uploading a service-account key.
- Default model: `veo-3.1-fast-generate-001`; output is sent to `GCS_OUTPUT_URI`.
- Generation is asynchronous; poll `/api/jobs/:id` while the same server instance is alive.

## Wan 2.1
Deploy Wan 2.1 on a GPU provider exposing an HTTP JSON endpoint. Set `WAN21_API_URL` and `WAN21_API_KEY`. This adapter sends `{ "prompt", "aspect_ratio", "duration" }` with Bearer auth. Providers differ: adapt the request, status polling and output URL mapping to the exact provider contract.

## Google Flow
Flow is a manual handoff only. This package does not automate login or claim a general-purpose Flow API.

## Included / limitations
- Documentary, text-to-video, image-to-video and Shorts workspace modes.
- Scene outline generation with dynamic movement and camera-direction prompts.
- Device speech preview (not a downloadable voiceover file).
- Basic evenly timed SRT draft (not word-level alignment).
- Browser local save, server JSON save/load and JSON export.
- Google Veo Vertex AI adapter and generic Wan hosted endpoint adapter.
- PWA manifest + service worker for installable/offline shell.
- Dockerfile and Cloud Run deployment script.
- No finished MP4 timeline renderer, audio mixing, licensed music, user accounts, production database, or signed native Android APK yet. Credentials, provider access, billing, GPU hosting and deployment must be supplied by the account owner.
