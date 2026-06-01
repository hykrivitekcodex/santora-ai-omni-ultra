---
name: Clerk Auth Setup
description: How Clerk is wired into this Tailwind v4 + Vite project, and the quirks that caused issues.
---

## Rules

1. **Tailwind v4 layer order**: `index.css` must have `@layer theme, base, clerk, components, utilities;` BEFORE `@import "tailwindcss"`, then `@import "@clerk/themes/shadcn.css"` after it. Without this, Clerk styles clash with Tailwind's reset.

2. **Vite optimize:false**: `tailwindcss({ optimize: false })` in `vite.config.ts` is required when Clerk CSS layers are present — lightningcss optimization strips the Clerk layer declarations.

3. **publishableKeyFromHost**: Must be imported from `@clerk/react/internal` on the client side (not `@clerk/shared/keys`). The server side uses `@clerk/shared/keys`.

4. **Clerk proxy path**: `CLERK_PROXY_PATH` + `clerkProxyMiddleware()` must be registered in `app.ts` BEFORE `cors()` and `express.json()`. `clerkMiddleware()` goes after CORS/body parsing.

5. **cssLayerName**: Pass `cssLayerName: "clerk"` in the appearance object to keep Clerk styles in the declared layer.

**Why:** Tailwind v4's new CSS cascade layer system conflicts with Clerk's injected styles unless both the layer order declaration and vite optimization flag are set correctly.
