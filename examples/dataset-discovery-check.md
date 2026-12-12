# Check a static dataset release

Run the [check](dataset-discovery-check.py) against generated HTML and discovery files with Python 3.10 or later. From the repository root, point it at the build folder and choose representative published pages. The root page is always included.

~~~sh
python3 examples/dataset-discovery-check.py /path/to/build --origin https://data.example.test --page /fieldnotes/example/
python3 examples/dataset-discovery-check.py /path/to/preview --origin https://data.example.test --page /fieldnotes/example/ --preview
~~~

The release check verifies the robots sitemap line, sampled canonical URLs, sitemap dates, titles and descriptions, social image metadata, the Dataset record and one typed download URL, a nonempty `llms.txt`, and an RSS or Atom root in `feed.xml`. The preview check requires robots `noindex` or its equivalent `none` in every sampled page. It operates on local files.

Derive sitemap dates and the Dataset modification date from verified build inputs. Use the dataset's own license and citation, and confirm the published CSV or JSON download returns its expected format. These checks cover structure and provide a short deployment gate. Search ingestion and download delivery have their own readbacks. [Dataset Search guidance](https://developers.google.com/search/docs/appearance/structured-data/dataset) · [Google robots meta guidance](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag).

After publication, use a fixed event name for each download format you want to count. Betterloop can record a named event when your analytics permission allows it. Keep crawler and export validation outside the visitor event count. [Custom event counts](https://betterloopai.com/docs/analytics#custom-event-counts).
