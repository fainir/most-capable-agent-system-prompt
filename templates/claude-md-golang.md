# CLAUDE.md example for a Go project (Golang)

Copy the block to `CLAUDE.md` in the root of your repository, or to `AGENTS.md` for Codex and others. Change the names, and delete what does not fit.

```markdown
# Shop

Order service behind the web shop. Go 1.27, `net/http`, PostgreSQL with pgx.

## Commands
- Start: `go run ./cmd/shop`, then http://localhost:8080
- One test: `go test ./internal/cart -run '^TestTotal$' -v`
- One case of a table test: `go test ./internal/cart -run '^TestTotal$/^negative$' -v`
- All tests: `go test ./...`, before a pull request `go test -race ./...`
- Checks: `go vet ./...`, and `gofmt -l .` must print nothing
- After changing imports: `go mod tidy`

`(cached)` in the output means that the test did not run again. Add `-count=1` when it has to.

## Go 1.27, not older versions
- Look in the standard library before you add a module: `slices`, `maps`, `cmp`, `log/slog`, and now `uuid`.
- `new(30)` gives a pointer to a value. No `ptr()` helper.
- `wg.Go(func() { ... })` in place of `wg.Add(1)` and `defer wg.Done()`.
- No `tc := tc` in loops. Every round has its own variable.

## Code
- Wrap an error with what was being done: `fmt.Errorf("load order %d: %w", id, err)`. Test it with `errors.Is` or `errors.AsType`, never by its text.
- Return an error or log it, not both.
- `ctx` is the first parameter of everything that waits. Never keep it in a struct.
- An interface is small and is declared where it is used, not next to the type that fulfils it.
- Every goroutine has a clear end. If you cannot say who stops it, do not start it.

## Tests
- Table tests with named cases and `t.Run`. A helper calls `t.Helper()`.
- Use `t.Context()` and `t.TempDir()`. For timers use `testing/synctest`, no `time.Sleep`.

## Careful
- Files that start with `// Code generated` are not edited. Change their source and run `go generate ./...`.
- Do not raise the `go` line in `go.mod` on the way.
- Ask before you add a module.
```

## Why these lines

| Line | What happens without it |
|---|---|
| `-run '^TestTotal$'` | `-run TestTotal` also runs `TestTotalWithTax` and every other name that contains it |
| `(cached)` and `-count=1` | Go repeats the last result as long as the code, the environment variables and the files of the module that the test read are the same. A test that depends on a database looks fine although nothing ran |
| `new(30)` | Allowed [since Go 1.26](https://go.dev/doc/go1.26). Agents still write a helper function for it |
| `wg.Go` | Added [in Go 1.25](https://go.dev/doc/go1.25). It cannot forget `Done` |
| No `tc := tc` | Needed until [Go 1.22](https://go.dev/doc/go1.22), noise since then |
| `uuid` | In the standard library [since Go 1.27](https://go.dev/doc/go1.27). An agent would add a module for it |
| The `go` line stays | It decides which language features compile, for you and for everyone who imports the module |

## Lines for other setups

**golangci-lint:** `golangci-lint run ./...` in place of `go vet ./...`

**An older Go version:** write yours into the first lines, and delete what came later. The links above say what came when.

**Bringing old code up to date** is a task of its own, and Go has a command for it since 1.26: [`go fix -diff ./...`](https://go.dev/blog/gofix) shows the changes, `go fix ./...` makes them.

---

The test, vet, gofmt and tidy commands ran in a new module on December 30, 2026. The rest was checked against the release notes of Go 1.22 to 1.27. Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
