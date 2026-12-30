# CLAUDE.md example for a Next.js project (Next.js 16, App Router)

Copy the block to `CLAUDE.md` in the root of your repository. Change the names, and delete what does not fit.

Next.js writes a file of its own for agents: since 16.3, `next dev` keeps a block in `AGENTS.md` that points to the documentation of your installed version. Claude Code reads only `CLAUDE.md` when both files are there, so the example starts with a line that brings `AGENTS.md` in.

```markdown
@AGENTS.md

# Shop

The web shop. Next.js 16 with the App Router and Cache Components, React 19, TypeScript, Tailwind CSS 4.

## Commands
- Install: `npm ci`
- Start: `npm run dev`, then http://localhost:3000
- Types: `npx next typegen && npx tsc --noEmit`
- Lint: `npm run lint`. `next build` does not lint, and `next lint` no longer exists.
- One test: `npx vitest run lib/cart.test.ts -t "empty cart"`
- One browser test: `npx playwright test tests/checkout.spec.ts`
- Build: `npm run build`. It may run while the dev server is running.

## Next.js 16, not older versions
- Unsure about an API? Read `node_modules/next/dist/docs/`, not your memory.
- `params`, `searchParams`, `cookies()`, `headers()` and `draftMode()` have to be awaited.
- Code that runs before a request is in `proxy.ts`. The name `middleware.ts` is deprecated.
- `revalidateTag('orders', 'max')` needs its second argument. Use `updateTag('orders')` in a Server Action when the person must see the change at once.
- Data is fetched on every request unless a function says `'use cache'`. Fetch it inside `<Suspense>`.

## Code
- Components run on the server. Add `'use client'` only to the small part that needs state or events.
- Changes to data are Server Actions in `app/actions/`. Each one checks who is calling and validates its input: anyone can send it a request.

## Tests
- Vitest for functions and client components. `async` Server Components need a browser test.

## Careful
- Variables that start with `NEXT_PUBLIC_` end up in the browser. No keys or passwords there.
- Leave the block between the `nextjs-agent-rules` marks in `AGENTS.md`. `next dev` writes it again.
- Ask before you add a dependency.
```

## Why these lines

| Line | What happens without it |
|---|---|
| Read the documentation in `node_modules` | Next.js has shipped it [with the package since 16.2](https://nextjs.org/docs/app/guides/ai-agents), because agents know older versions better than yours |
| Await `params` and the others | In version 15 this still worked without `await`. In 16 [it does not](https://nextjs.org/docs/app/guides/upgrading/version-16#async-request-apis-breaking-change) |
| `npm run lint` | [`next lint` was removed](https://nextjs.org/docs/app/guides/upgrading/version-16#next-lint-command), and a build that passes says nothing about lint |
| `next typegen` before `tsc` | It creates the types for your routes, such as `PageProps<'/orders/[id]'>`. Without a build or a dev server they [do not exist yet](https://nextjs.org/docs/app/api-reference/cli/next#next-typegen-options) |
| Each Server Action checks the caller | It can be reached [with a plain POST request](https://nextjs.org/docs/app/guides/data-security), also when no button in your app calls it |
| Browser tests for `async` components | Vitest [does not support them](https://nextjs.org/docs/app/guides/testing/vitest) |

## Lines for other setups

**Without Cache Components** (`cacheComponents` is not set in `next.config.ts`): delete the line about `'use cache'`.

**Still on Next.js 15:** keep `middleware.ts`, delete the `proxy.ts` and `revalidateTag` lines and the sentence about building while the dev server runs, and lint with ESLint directly. `next lint` is deprecated there.

**Biome in place of ESLint:** `npm run lint` runs `biome check`, and `npm run format` formats.

---

Checked on December 30, 2026 against the Next.js 16 documentation. Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
