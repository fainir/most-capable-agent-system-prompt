# CLAUDE.md example for C# and .NET (ASP.NET Core)

Copy the block to `CLAUDE.md` in the root of your repository, or to `AGENTS.md` for Codex and others. Change the names, and delete what does not fit.

```markdown
# Shop

Order service behind the web shop. .NET 10, C# 14, ASP.NET Core minimal APIs, EF Core, xUnit v3.

## Commands
- Build: `dotnet build`
- Start: `dotnet run --project src/Shop.Api`
- One test: `dotnet test --project tests/Shop.Tests --filter-method "Shop.Tests.OrderTests.Total_of_empty_order"`
- All tests: `dotnet test`
- Format: `dotnet format`, only check: `dotnet format --verify-no-changes`

Before you say it is done: the build has no warnings, all tests pass, and the format check is clean.

## Code
- Nullable reference types are on, and warnings are errors. Fix the cause. No `!` and no `#pragma warning disable`.
- Asynchronous all the way: names end in `Async`, a `CancellationToken` is taken and passed on. Never `.Result` or `.Wait()`.
- Endpoints return `TypedResults` with records from `Contracts/`. Never return an EF entity.
- `HttpClient` comes from `IHttpClientFactory`, the current time from `TimeProvider`.
- Log with placeholders: `logger.LogInformation("Order {OrderId} paid", id)`, not with `$"..."`.
- C# 14. Nothing from C# 15, such as `union` types.

## Packages
- Versions are in `Directory.Packages.props`, not in the `.csproj` files. Add with `dotnet package add <name> --project src/Shop.Api`, and ask first.

## Tests
- A bug fix starts with a test that fails without it.
- Tests for endpoints use `WebApplicationFactory`. Database tests use the real database engine, not the in-memory provider.

## Careful
- After a change to the model: `dotnet ef migrations add <Name> --project src/Shop.Data --startup-project src/Shop.Api`. Never edit a migration that is on main, and never the model snapshot.
- Passwords and keys for development: `dotnet user-secrets`. Never in `appsettings.json`.
```

## Why these lines

| Line | What happens without it |
|---|---|
| The exact command for one test | It depends on the test runner, see below. With the wrong option, the command fails or runs everything |
| Never `.Result` | It blocks a thread while it waits, and can lock up the whole service under load |
| `IHttpClientFactory` | A new `HttpClient` per request can [use up all ports](https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines) |
| Versions in `Directory.Packages.props` | With [central package management](https://learn.microsoft.com/en-us/nuget/consume-packages/central-package-management), a version in a `.csproj` file [is an error](https://learn.microsoft.com/en-us/nuget/reference/errors-and-warnings/nu1008) |
| No C# 15 | It belongs to .NET 11. An agent may know it and use it, and .NET 10 projects [do not compile it](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/configure-language-version) |

## Which command runs one test?

Look into `global.json`. Since the .NET 10 SDK it can [choose the test runner](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-test).

| `global.json` | xUnit v3 | MSTest |
|---|---|---|
| `"test": { "runner": "Microsoft.Testing.Platform" }` | `dotnet test --filter-method "<full name>"` | `dotnet test --filter "FullyQualifiedName~OrderTests"` |
| No `runner`, or `VSTest` | `dotnet test --filter "FullyQualifiedName~OrderTests"` | the same |

With the first one, a project is named with `--project`. With VSTest it stands alone: `dotnet test tests/Shop.Tests`.

On the .NET 8 and 9 SDK the switch is in the project file, `TestingPlatformDotnetTestSupport`. If it is `true` there, the options of the first line come after two dashes: `dotnet test -- --filter-method "<full name>"`.

## Lines for other setups

**.NET 9 or older:** `dotnet add src/Shop.Api package <name>`, the older word order. For one test see the table above.

**Blazor or MVC:** name the project that has the pages, and what to open in the browser to see a change.

**Unity:** none of the commands above apply. Write down how you run the edit mode tests, and that `.meta` files are committed together with their assets.

---

Checked on December 30, 2026 against Microsoft's documentation for .NET 10 and .NET 11, and that of [xUnit.net v3](https://xunit.net/docs/getting-started/v3/microsoft-testing-platform). Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
