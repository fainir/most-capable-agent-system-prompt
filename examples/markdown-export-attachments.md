# Check a Markdown export with two attachments

Two source images can share a filename. A portable export saves both images with distinct filenames and links to them from the Markdown.

Open the [sample release note](markdown-export-bundle/Release%20notes.md) to see the expected result. Its title and checklist are part of the handoff. The attachments live in a sibling folder and both links work after the whole bundle moves.

## Verify the files after moving the bundle

From the repository root, copy [the entire sample folder](markdown-export-bundle/) to a new location. Use it as your first check.

```sh
bundle_copy=$(mktemp -d "${TMPDIR:-/tmp}/markdown-bundle.XXXXXX")
cp -R examples/markdown-export-bundle "$bundle_copy/"
bundle="$bundle_copy/markdown-export-bundle"
```

In the same terminal, run the check on the folder in `bundle`. It verifies both links and compares each attachment with its reference image.

```sh
python3 -I - "$bundle" "${note_name:-Release notes.md}" "${assets_dir:-Release notes-assets}" "${before_name:-diagram.png}" "${after_name:-diagram-2.png}" <<'PY'
import sys
from pathlib import Path
from urllib.parse import quote

def require(condition, message):
    if not condition:
        raise SystemExit(message)

reference = Path("examples/markdown-export-bundle")
bundle_arg, note_name, assets_dir, before_name, after_name = sys.argv[1:]
bundle = Path(bundle_arg)
folder = Path(assets_dir)
require(not folder.is_absolute() and ".." not in folder.parts, "Set assets_dir relative to the note.")
require(all(Path(name).name == name for name in (note_name, before_name, after_name)), "Pass filenames without folders.")
require(before_name != after_name, "The two exported images need different filenames.")
note_path = bundle / note_name
require(note_path.is_file(), f"Missing Markdown note: {note_path}")
note = note_path.read_text(encoding="utf-8")
require(note.startswith("# Release notes\n"), "Expected the Release notes heading first.")
require(any(f"- [{state}] Ready to hand off" in note for state in " x"), "Missing the Ready to hand off task.")
images = [
    ("Before", before_name, "diagram.png"),
    ("After", after_name, "diagram-2.png"),
]
for label, name, original in images:
    relative = folder / name
    paths = [relative.as_posix(), "./" + relative.as_posix()]
    links = [link for path in paths for link in (f"![{label}]({quote(path)})", f"![{label}](<{path}>)")]
    require(any(link in note for link in links), f"Missing {label} image link to {relative}.")
    actual = bundle / relative
    require(actual.is_file(), f"Missing attachment: {relative}")
    expected = reference / "Release notes-assets" / original
    require(actual.read_bytes() == expected.read_bytes(), f"{label} image differs from its reference: {relative}")
print(f"Both original images survived in {bundle}")
PY
```

Exchange the two images in your copied folder and rerun the Python block on that same copy. It should fail. Swap them back before opening the note in a Markdown renderer and checking that **Before** is blue and **After** is orange.

## Test your exporter

Use the [blue image](markdown-export-bundle/Release%20notes-assets/diagram.png) and the [orange image](markdown-export-bundle/Release%20notes-assets/diagram-2.png) as inputs. Name both `diagram.png` in separate source folders. Export a note titled **Release notes** with the same image labels and checklist to an empty destination.

Set `bundle` to the directory containing your exported Markdown note. If your exporter uses other filenames, set `note_name`, `before_name` and `after_name` to match. Set `assets_dir` to the image folder relative to the note, or to `.` if the images sit beside it. Rerun just the Python block from the repository root.

## Optional browser edit

[Open Plainer’s guest workspace](https://plainer.app/try?utm_source=github&utm_medium=readme&utm_campaign=markdown_export_attachments). I build Plainer. Upload `Release notes.md` and open it. On a phone, tap **+** (File actions) and choose **Upload files**. Tick **Ready to hand off**, then choose **⋮** (More note actions) and **Download**. Replace `Release notes.md` in your copied bundle with the download, or set `note_name` to the downloaded filename, then rerun the check. The browser step checks the note and its link text. Open the assembled bundle in a Markdown renderer to see the images.
