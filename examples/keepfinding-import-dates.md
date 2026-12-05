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
