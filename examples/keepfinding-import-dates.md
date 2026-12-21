# Check the dates in a KeepFinding import

Try a small export in a guest library before moving your bookmarks. Use a fresh signed-out browser session for each sample.

| Export | Test file | Saved date in the file |
| --- | --- | --- |
| Pocket | [Pocket CSV](pocket-test.csv) | 2025-11-01 UTC |
| Raindrop | [Raindrop CSV](raindrop-dates-test.csv) | 2024-03-01 UTC |
| Browser bookmarks | [Bookmarks HTML](browser-bookmark-date-test.html) | 2024-02-15 UTC |

1. Open a sample file in GitHub. On desktop, choose **Download raw file**. On a phone, open **Edit and raw actions** and choose **Download**.
2. In a signed-out browser, open the matching [Pocket importer](https://keepfind.ing/pocket?utm_source=github&utm_medium=readme&utm_campaign=mcasp-bookmark-date-check), [Raindrop importer](https://keepfind.ing/raindrop?utm_source=github&utm_medium=readme&utm_campaign=mcasp-bookmark-date-check) or [browser bookmarks importer](https://keepfind.ing/?import=1&utm_source=github&utm_medium=readme&utm_campaign=mcasp-bookmark-date-check).
3. On Pocket or Raindrop, select the import button for that service. Choose the sample file in the import panel. The preview should recognize the format and show one link. The HTML sample should also show the **Reading** folder and the date from the file.
4. Choose **Import 1 link** to save the sample. Close Settings and find the sample in **All saved**. Compare the card’s **Saved** age with the date in the table. These samples should show an age in years. Reload and confirm the sample and its **Saved** label are the same.

When you are ready to move your own bookmarks, open the import panel in your regular library and review your export's preview before saving it. Browser bookmark exports use the HTML format. [Export bookmarks from Chrome](https://support.google.com/chrome/answer/96816?hl=en) · [Export bookmarks from Firefox](https://support.mozilla.org/en-US/kb/export-firefox-bookmarks-to-backup-or-transfer).

## Check repeated bookmarks

Omux’s [merged bookmark import fix](https://github.com/bibek200620/omux/pull/28) counts accepted bookmarks after deduplication. You can try the same case in KeepFinding.

1. Download the [duplicate-heavy bookmarks HTML file](browser-bookmark-duplicate-test.html) using the same GitHub download steps above. It has 2,000 copies of the first URL, then one second URL.
2. In a fresh private browsing session, open the [KeepFinding bookmarks preview](https://keepfind.ing/?import=1&utm_source=github&utm_medium=readme&utm_campaign=omux_bookmark_import) and choose the downloaded sample.
3. Check that the preview shows **2 links** and **1,999 repeated in the file**. You can close it before saving.

### Remove one imported bookmark

Use the two sample links in a fresh guest library to check what happens when one imported bookmark goes stale.

1. From the preview, choose **Import 2 links**. Close Settings and search for **First bookmark**.
2. Open the card’s three-dot menu, **Options for First bookmark**, and choose **Archive**. Clear or close search, then open **Archive** from the navigation menu. On a phone, open **Menu** to find it.
3. The sample bookmark can be restored here. To remove it permanently, open its options and choose **Delete forever**. Click **Delete forever** in the confirmation dialog only if it names **First bookmark**.
4. Reload, then open **Archive** again and check that **First bookmark** is gone. Open **All saved** to verify that **Second bookmark** is still in the library.

### Check bookmarks with the same title

Omux merged its [single-bookmark removal fix](https://github.com/Omnix-hq/omux/pull/122) after a Mac keyboard test confirmed that removing one of two equal titles kept both remaining bookmarks in order.

1. Download the [three-bookmark HTML file](browser-bookmark-same-title-test.html). It contains the three fictional links used in the Omux test.
2. In a fresh private browser session, open the [KeepFinding bookmarks preview](https://keepfind.ing/?import=1&utm_source=github&utm_medium=readme&utm_campaign=mcasp-omux-same-title) and choose that file.
3. Confirm that the preview says **3 links · read as browser bookmarks**. In the sample file, the two entries called **Shared title** point to `/shared-first` and `/shared-last`. For this check, stop at the preview.

Use the same preview to check the link count in an export from your own browser before importing.

### Save and reopen two bookmarks with the same title

The [two-guide sample](browser-bookmark-two-export-guides.html) links to the official Chrome and Firefox instructions. Both bookmarks are named **Export bookmarks**, with a different destination for each browser.

1. Open the sample on GitHub. On desktop, choose **Download raw file**. On a phone, open **Edit and raw actions** and choose **Download**. Open the [bookmark importer](https://keepfind.ing/?import=1&utm_source=github&utm_medium=readme&utm_campaign=keepfinding-bookmark-reopen) in a regular browser window where you’re signed out of KeepFinding.
2. Choose the sample file. When the preview shows **2 links · read as browser bookmarks**, choose **Import 2 links** and close Settings.
3. Reload. If Settings opens again, close it. In **All saved**, find the two bookmarks named **Export bookmarks**. Choose the card from `support.mozilla.org` and select **Open original** for the Firefox instructions. The `support.google.com` card leads to the Chrome instructions.
4. When you need the instructions again, reopen the same guest library in that browser and choose the bookmark by its domain.

## Check localized bookmark folders

These two synthetic HTML files match folder markers used by Chrome and Firefox. They use translated browser container names and contain only fictional bookmarks.

| Input | Folders that hold links, in order | Loose links |
| --- | --- | ---: |
| [Chrome-shaped HTML](browser-bookmark-chrome-folders.html) | `Guides & labs` and `Guides & labs / Reference` | 1 |
| [Firefox-shaped HTML](browser-bookmark-firefox-folders.html) | `Équipe & recherche / Sources` | 1 |

Chrome writes `PERSONAL_TOOLBAR_FOLDER` on its bookmarks bar. Firefox writes that marker for its toolbar and `UNFILED_BOOKMARKS_FOLDER` for its unfiled root. Both formats use a heading followed by a nested `DL` to hold a folder’s children. The Chrome sample has two bookmarks named **Setup** with different URLs. The Firefox sample has an accented folder name and a description after the bookmark. [Chromium writer](https://chromium.googlesource.com/chromium/src/+/HEAD/chrome/browser/bookmarks/bookmark_html_writer.cc) · [Firefox writer](https://searchfox.org/firefox-main/source/toolkit/components/places/BookmarkHTMLUtils.sys.mjs).

Try either file in the [KeepFinding guest preview](https://keepfind.ing/?import=1&utm_source=github&utm_medium=issue&utm_campaign=sisu_bookmark_folders). The Chrome file previews **3 links** with **Guides & labs** as the proposed list. The Firefox file previews **2 links** with **Équipe & recherche** as the proposed list. You can check both without saving a bookmark. KeepFinding uses the top-level user folder for the list and nested folder names for topics. The loose bookmark in each file has no proposed list.

For a browser’s outgoing HTML round trip, create the same small tree in a test profile in Chrome and Firefox and export both files. Import them into the browser under test, export again, then open its exported file in clean Chrome and Firefox profiles. Compare the user-created folder paths, link titles, URLs and order inside each browser’s import container. [Chrome HTML import](https://support.google.com/chrome/answer/96816?hl=en) · [Firefox HTML import](https://support.mozilla.org/en-US/kb/import-bookmarks-html-file).
