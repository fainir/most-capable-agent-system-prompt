# CLAUDE.md template, with examples for Python, React, Next.js, Java, Go and C#

Copy this block into a file named `CLAUDE.md` in the root of your project. Fill in the brackets, then **delete every line that does not apply**. For Codex, GitHub Copilot and others, name the same file `AGENTS.md`.

```markdown
# <Project>

<One sentence: what it is and who uses it. Then the main tools with their versions.>

## Commands
- Install: `<command>`
- Start: `<command>`, then <address>
- One test: `<command with a real file and a real test name>`
- All tests: `<command>`
- Lint and format: `<command>`
- Types or build: `<command>`

## Done means
- The change has a test, and all tests, lint and types pass.
- <What to look at in the running app, such as the page at phone width.>

## Done differently here
- <The helper, pattern or folder to use, and the old one not to copy.>
- <What changed in the version you use, if most tutorials show the older way.>

## Careful
- Do not edit: <generated files, migrations that already ran>.
- Ask first: <new dependencies, deploys, changes to the public API>.
- Needs to run: <database, environment variables, see .env.example>.
```

## Filled in for your stack

Each of these is a complete file for a made-up shop, with the reason for the lines that matter.

| Stack | One mistake it prevents |
|---|---|
| [Python](claude-md-python.md): uv, pytest, Ruff, with notes for FastAPI and Django | `pip install`, which goes past the lockfile |
| [React and TypeScript](claude-md-react-typescript.md): Vite, Vitest | `tsc --noEmit`, which checks nothing in a new Vite project |
| [Next.js](claude-md-nextjs.md): version 16, App Router | `next lint` and `middleware.ts`, from older versions |
| [Java](claude-md-java-spring-boot.md): Spring Boot 4, Maven or Gradle | `@MockBean`, which no longer exists |
| [Go](claude-md-golang.md) | A cached test result taken for a fresh one |
| [C#](claude-md-csharp-dotnet.md): .NET 10, ASP.NET Core | `--filter`, when the test runner wants another option |

## What to write, and what to leave out

Ask of every line: would the agent get this wrong without it? If not, delete it.

| Write down | Leave out |
|---|---|
| Exact commands, above all how to run a single test | What the folders and files already show |
| Decisions you cannot see in the code | General advice such as "write clean code" |
| Old code that is still there but should not be copied | Long explanations. Link to them |
| What you have corrected twice | Rules that a formatter, linter or [hook](https://code.claude.com/docs/en/hooks-guide) can enforce |

## Questions

**How long may it be?**
Anthropic recommends [fewer than 200 lines](https://code.claude.com/docs/en/memory#write-effective-instructions). Codex stops adding instruction files at [32 KiB](https://learn.chatgpt.com/docs/agent-configuration/agents-md). The examples here have about 30.

**`CLAUDE.md` or `AGENTS.md`?**
Use `AGENTS.md` if other tools work in the repository too. Claude Code reads it as well when there is no `CLAUDE.md` and no `CLAUDE.local.md`: [does Claude Code read AGENTS.md?](../docs/does-claude-code-read-agents-md.md)

**Where does the file go?**
In the root of the project, committed with the code. `~/.claude/CLAUDE.md` is for your own rules in all projects, `CLAUDE.local.md` for your own rules in one project. A `CLAUDE.md` in a subfolder is read when Claude works on files there.

**Can Claude write it for me?**
Yes, `/init` writes a first version from your code. It gets better when you cut it. `/doctor prompt-audit` finds lines that are outdated or contradict each other.

**Claude does not follow a line. What now?**
Look for a second line that says something else, and shorten the file. If the rule must hold every time, it belongs in a hook or in your tests, because `CLAUDE.md` is advice and not a lock.

**I want rules for how the agent works, not facts about the project.**
The [short version](../short/AGENTS.md) of our prompt has them: plan, check the result, remember, and know when to stop. It can stand above the block on this page.

---

Checked on December 30, 2026 against the documentation of [Claude Code](https://code.claude.com/docs/en/memory) and [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md). MIT license, copy what you like. Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
