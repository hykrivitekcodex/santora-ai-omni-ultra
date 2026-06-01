# Santora AI

A powerful multi-mode AI chatbot powered by NVIDIA's language models. Chat, code, plan, and build apps — all in one sleek interface.

## Run & Operate

- `pnpm --filter @workspace/api-server run dev` — run the API server (port 8080)
- `pnpm --filter @workspace/santora-ai run dev` — run the frontend (port 18794)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string
- Required secret: `NVIDIA_API_KEY` — NVIDIA API key from https://build.nvidia.com

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- Frontend: React + Vite + Tailwind CSS + shadcn/ui
- API: Express 5
- DB: PostgreSQL + Drizzle ORM
- AI: NVIDIA API (OpenAI-compatible) via `meta/llama-3.3-70b-instruct`
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Build: esbuild (CJS bundle)

## Where things live

- `lib/api-spec/openapi.yaml` — OpenAPI spec (source of truth)
- `lib/db/src/schema/` — Drizzle schema (conversations, messages)
- `lib/integrations-openai-ai-server/src/client.ts` — NVIDIA AI client (OpenAI SDK + NVIDIA base URL)
- `artifacts/api-server/src/routes/openai/` — Chat conversation + streaming message routes
- `artifacts/santora-ai/src/pages/chat.tsx` — Main chat UI

## Architecture decisions

- NVIDIA's API is OpenAI-compatible, so we use the OpenAI SDK with a custom `baseURL` pointing to `https://integrate.api.nvidia.com/v1`
- Streaming responses use SSE (Server-Sent Events) — the frontend uses raw `fetch` + `ReadableStream` since Orval can't generate typed hooks for streaming endpoints
- Auto-title generation: after the first message in a "New Conversation", a secondary API call generates a short title
- 4 chat modes (General, Coding, Planning, App-Making) inject different system prompts server-side

## Product

- Multi-mode AI chat: General, Coding, Planning, App-Making
- Persistent conversation history stored in PostgreSQL
- Real-time streaming responses from NVIDIA LLMs
- Conversation sidebar with create/delete support

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- Always run `pnpm --filter @workspace/api-spec run codegen` after changing `openapi.yaml`
- The `lib/integrations-openai-ai-server` template files (image/audio clients) check for NVIDIA_API_KEY — keep them updated if the env var name changes
- NVIDIA model used: `meta/llama-3.3-70b-instruct` — change in `artifacts/api-server/src/routes/openai/messages.ts`

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
