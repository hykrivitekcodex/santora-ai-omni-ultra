---
name: NVIDIA AI setup
description: How NVIDIA's OpenAI-compatible API is wired in this project, and what to watch out for when using the ai-integrations-openai template.
---

When using NVIDIA's API instead of OpenAI's Replit integration:

**Rule:** Patch all three client files in `lib/integrations-openai-ai-server/src/` — `client.ts`, `image/client.ts`, and `audio/client.ts` — to use `NVIDIA_API_KEY` and `baseURL: "https://integrate.api.nvidia.com/v1"`. The template defaults to `AI_INTEGRATIONS_OPENAI_BASE_URL` / `AI_INTEGRATIONS_OPENAI_API_KEY` which throw at startup if not set.

**Why:** All three files perform env-var checks at module load time. If any one is missed, the server crashes on boot even if you don't use that sub-module (image/audio), because the barrel export pulls them all in.

**Model used:** `meta/llama-3.3-70b-instruct` (text chat). Image generation uses `stability/stable-diffusion-xl-base-1.0`.

**How to apply:** Any time `ai-integrations-openai` template files are copied into a project that uses NVIDIA instead of Replit-managed OpenAI, do a find-replace of all three client files before the first server start.
