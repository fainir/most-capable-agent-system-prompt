# TypeScript session summary

## Concepts covered

- Discriminated unions
- Narrowing with a literal `kind`

## What went well

I used `kind` to choose the right branch. The success branch formats the number, and the error branch returns its message.

```ts
type Outcome =
  | { kind: "success"; value: number }
  | { kind: "error"; message: string }

function describe(result: Outcome): string {
  return result.kind === "success" ? result.value.toFixed(2) : result.message
}
```

## Review next

- [ ] Handle a third result with an exhaustive switch
- [ ] Explain why `unknown` needs a guard
- [ ] Save two example inputs for the next session
