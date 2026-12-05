# Carry a game asset shortlist to another browser

Free Game Dev Assets keeps its shortlist in the current browser. Its licence-change OPML already includes the page address for each selection. Turn those addresses into an HTML bookmark folder to preview in KeepFinding or hand to a teammate. [Catalog shortlist request](https://github.com/TMHSDigital/Free-Game-Dev-Assets/issues/357).

## Try two bookmarks first

1. Open [the sample bookmarks file](game-asset-shortlist.html) on GitHub. On desktop, select **Download raw file**. On a phone, open **Edit and raw actions**, then **Download**.
2. In a fresh signed-out browser session, open [KeepFinding’s bookmarks importer](https://keepfind.ing/?import=1&utm_source=github&utm_medium=readme&utm_campaign=game_asset_shortlist). Choose the sample file.
3. Check that the preview shows **2 links** and offers to make a list called **Game asset shortlist**. If you want to keep them, select **Import 2 links** and find both under **All saved**.

## Convert your shortlist

1. In the catalog’s shortlist, select **Follow licence changes (OPML)**. Download [the Python script](asset-opml-to-bookmarks.py) with GitHub’s raw-file download.
2. From the folder holding both files, run the command below. The script runs locally and reads the page links in `htmlUrl`. It puts one copy of each exact page link in the resulting folder. [Sample OPML](game-asset-shortlist.opml).

```sh
python3 asset-opml-to-bookmarks.py licence-changes.opml > game-asset-bookmarks.html
```

3. Review the resulting file in the bookmarks importer before saving it or sharing it. Keep the original OPML for licence-change subscriptions and `CREDITS.md` for attribution details. The HTML folder carries the page names and links.
