# Does Claude Code read AGENTS.md?

**Yes, since version 2.1.277 (September 2026), as long as the project has no `CLAUDE.md`.** If it has one, Claude Code reads only the `CLAUDE.md`. To have both read, put this line into the `CLAUDE.md`:

```markdown
@AGENTS.md
```

## Which file is read?

| Your project has | Claude Code reads |
|---|---|
| Only `AGENTS.md` | `AGENTS.md` |
| Only `CLAUDE.md` | `CLAUDE.md` |
| Both | Only `CLAUDE.md` |
| Both, and `CLAUDE.md` contains `@AGENTS.md` | Both |
| `AGENTS.md` and your own `CLAUDE.local.md` | Only `CLAUDE.local.md`. Your private file switches the shared one off for you |

A `CLAUDE.md` in a folder above your project counts as well, and so does `.claude/CLAUDE.md`. Your personal `~/.claude/CLAUDE.md` does not count: it is read in any case.

## It does not read my AGENTS.md. Why?

1. **The version is too old.** Look with `claude --version`, update with `claude update`. On Amazon Bedrock and similar services, or with telemetry switched off, you need 2.1.281.
2. **There is a `CLAUDE.md` or `CLAUDE.local.md`** next to it or in a folder above. Add the line `@AGENTS.md` to it, or change the setting below.
3. **You have just updated.** Sometimes it takes until the second session after the update.
4. **The file has another name.** `AGENTS.local.md`, `AGENTS.override.md` and files in `.agents/` are not read.

To see what was loaded, type `/context all` and look at the list of memory files.

## Always read both, without the extra line

Type `/config` and set **Project instructions**:

| Value | What is read |
|---|---|
| `claude-md-or-agents-md` | `CLAUDE.md`, or `AGENTS.md` if there is none. This is the default |
| `claude-md-and-agents-md` | Both |
| `claude-md` | Only `CLAUDE.md` |

This is your own setting. The rest of your team does not get it, but everyone gets the line `@AGENTS.md`.

## What about a symlink?

`ln -s AGENTS.md CLAUDE.md` works on macOS and Linux. On Windows a symlink needs special rights, and Git may check it out as a text file with one line in it. The line `@AGENTS.md` works everywhere.

## Which other tools read AGENTS.md?

| Tool | `AGENTS.md` | `CLAUDE.md` |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/memory#agents-md) | Yes, if there is no `CLAUDE.md` | Yes |
| [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Yes, from the root of the project down to the folder you start it in, and `~/.codex/AGENTS.md` | No. You can add it: `project_doc_fallback_filenames = ["CLAUDE.md"]` in `~/.codex/config.toml` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions) | Yes, the nearest one in the folder tree | Yes, one in the root |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/gemini-md.md) | With `"context": { "fileName": ["AGENTS.md", "GEMINI.md"] }` in its settings | The same way |

[agents.md](https://agents.md/) lists more than twenty others, among them Cursor, Zed, Aider and Jules.

## So which one should I write?

- **Only Claude Code works in the project:** `CLAUDE.md`.
- **Several tools, or you do not know:** `AGENTS.md`, and no `CLAUDE.md`.
- **Several tools, and something that is only for Claude Code:** the shared part in `AGENTS.md`, and a short `CLAUDE.md` that starts with `@AGENTS.md`.

What to put in it: [an empty template and six filled examples](../templates/claude-md-template.md) for Python, React, Next.js, Java, Go and C#.

---

Checked on December 30, 2026 against the documentation of each tool. Something changed? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
