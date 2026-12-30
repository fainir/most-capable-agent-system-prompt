# CLAUDE.md example for React and TypeScript (Vite, Vitest)

Copy the block to `CLAUDE.md` in the root of your repository, or to `AGENTS.md` for Codex and others. Change the names, and delete what does not fit. For Next.js there is [another one](claude-md-nextjs.md).

```markdown
# Shop

The web shop in the browser. React 19, TypeScript 7, Vite 8, Vitest 5.

## Commands
- Install: `npm ci`
- Start: `npm run dev`, then http://localhost:5173
- One test: `npx vitest run src/cart.test.ts -t "empty cart"`
- All tests: `npx vitest run`
- Types: `npx tsc -b`. Not `npx tsc --noEmit`, which checks nothing here.
- Lint: `npm run lint`

Before you say it is done: types, lint and all tests pass, and you have looked at the page at 375 px and at full width.

## Code
- Fix the type in place of using `any`, `as` or `@ts-ignore`.
- Requests to the server are in `src/api/`. Components do not call `fetch`.
- Use the parts in `src/components/ui/` before you build a new button, field or dialog.
- `ref` is a normal prop in React 19. No `forwardRef` in new code.
- Work out values while rendering. `useEffect` is for things outside React, such as a timer or a map.

## Tests
- Find elements the way a person does: by role, label or text. Not by class name.
- A bug fix starts with a test that fails without it.

## Careful
- Every variable that starts with `VITE_` ends up in the browser. No keys or passwords there.
- `src/api/generated/` is written by `npm run generate`. Do not edit it.
- Ask before you add a dependency.
```

## Why these lines

| Line | What happens without it |
|---|---|
| `tsc -b`, not `tsc --noEmit` | The `tsconfig.json` of a new Vite project only points to two other files. We put a type error into one: `tsc --noEmit` reported nothing, `vite build` finished, and only `tsc -b` found it |
| Types as a step of their own | Vite removes the types and [does not check them](https://vite.dev/guide/features.html#transpile-only). A page that runs can be full of type errors |
| `vitest run`, with a file | Plain `vitest` stays open and watches in a terminal. `-t` without a file still [starts every test file](https://vitest.dev/guide/filtering) |
| No `forwardRef` | React 19 [does not need it any more](https://react.dev/reference/react/forwardRef), but most older code and tutorials have it |
| `useEffect` only for things outside React | Agents like to copy state in effects. It causes extra renders and bugs: [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect) |

## Lines for other setups

**pnpm:** `pnpm install --frozen-lockfile`, `pnpm vitest run ...`, `pnpm tsc -b`

**React Compiler is on:** "Do not add `useMemo`, `useCallback` or `memo` in new code. The compiler does it."

**Playwright**

```markdown
- One browser test: `npx playwright test tests/checkout.spec.ts --project=chromium`
```

---

The commands of the example ran in a new project on December 30, 2026, with Vite 8.4, Vitest 5.1, TypeScript 7.1 and React 19.3. Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
