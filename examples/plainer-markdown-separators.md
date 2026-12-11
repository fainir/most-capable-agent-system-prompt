# Test the blank line after Markdown front matter

Scratchpad’s [Markdown export proposal](https://github.com/Levieber/my-scratchpad/issues/162) writes one blank separator line after front matter and removes one on read when present. If the note body begins with its own blank line, that second line belongs to the body. With no separator, a first body line of `---` stays in the body.

Start with these two fictional files. On GitHub, use **Raw** to save the original bytes. In the expected body below, `\n` represents one line feed.

| File | Expected Scratchpad body |
|---|---|
| [Scratchpad note with a separator and a leading body blank](scratchpad-note-with-separator.md) | `\n---\n- [ ] Check the bridge map\n` |
| [Foreign note with no separator or final newline](scratchpad-foreign-without-separator.md) | `---\n- [ ] Check the bridge map` |

The two files use the same fictional ID. In the foreign case, the Scratchpad proposal imports the quoted title and tags and reports the ID among the ignored keys. These examples give the expected results for that proposal.

## Open and export both files in Plainer

1. Open the [free guest editor](https://plainer.app/try?utm_source=github&utm_medium=issue&utm_campaign=scratchpad_separator) and choose **Upload files**. On a phone, find it under **New**.
2. Reload the guest workspace. In **Drive**, open each file’s **Organize** menu and choose **Download file**.
3. Compare each download with its original. On macOS or Linux, place the inputs in `originals/` and the downloads in `exported/`. Run `cmp originals/scratchpad-note-with-separator.md exported/scratchpad-note-with-separator.md` and `cmp originals/scratchpad-foreign-without-separator.md exported/scratchpad-foreign-without-separator.md`. An exact match prints nothing.

Plainer preserves the complete Markdown text, including the YAML. Use the body table when testing Scratchpad’s parser and `cmp` when testing Plainer’s downloads. Choose **Sign up** from Drive to continue to account entry with both files still in the guest workspace.
