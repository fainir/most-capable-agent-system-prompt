# Review two sites before choosing monitoring

Run the same check on two sites you manage. Use the results to decide what belongs in each release ticket and whether both sites need ongoing monitoring.

## Run the two checks

1. [Open Betterloop’s free website check](https://betterloopai.com/check/from-two-site-review). Paste one public homepage and select **Check my site**. Try `https://plainer.app/` if you need an example.
2. Record the checked address, final address if it redirected, time and one finding or passed check. If the tool could not load the page, open that URL yourself and record the report as incomplete.
3. Run the check again with the second site. Try `https://betterloopai.com/` for the second example. Confirm the hostname changes in the report heading. Keep one release ticket per site.

| Site | Final page and time | Finding or passed check | Next test |
| --- | --- | --- | --- |
| First site |  |  |  |
| Second site |  |  |  |

For example, follow a redirect to its final page before interpreting a canonical finding. After publishing a fix, choose **Recheck this page** in the completed report and compare the new finding against the same address. If you updated a share image, compare the **Open Graph image URL** and **X image URL** rows with the addresses you published. The report hides query strings and fragments. Check the page source if those parts changed. The free check reads one submitted page at a time.

## GitHub Pages share preview

Motion Commons reported that its `/docs/` page returned 404. After the repair, both published pages return HTTP 200. Each declares its own final URL as the canonical and `og:url`. Both declare the same 1200 × 630 PNG as their first `og:image`. [Original report and repair](https://github.com/RamezHany/motion-commons/issues/638) · [Home](https://ramezhany.github.io/motion-commons/) · [Docs](https://ramezhany.github.io/motion-commons/docs/)

The image works at `/motion-commons/social-preview.png`. The shorter `/social-preview.png` at the domain root returns HTTP 404. Compare the first declared image address with the project’s published base path. [GitHub Pages site paths](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#types-of-github-pages-sites) · [First-image ordering](https://ogp.me/#array)

1. On your published homepage and a nested page, view the page source and compare the final page URL with the canonical and `og:url`.
2. Open each page’s first `og:image` address. Check the HTTP status, image type and dimensions.
3. If the path is wrong, build the full image address from the published project base URL, including the trailing slash. Redeploy and repeat the same two checks. [Next.js basePath](https://nextjs.org/docs/pages/api-reference/config/next-config-js/basePath)

To check the example image from a terminal, run:

```sh
curl -fsS https://ramezhany.github.io/motion-commons/social-preview.png | file -
```

The expected output includes `PNG image data, 1200 x 630`. You can also [run the free Betterloop report](https://betterloopai.com/check/from-two-site-review) on one page at a time and compare the report after the next deployment.

## React streaming share preview

Save the published HTTP response to check what a link preview service receives. In [this reported streaming case](https://github.com/modelence/modelence/issues/533), the server writes the document head, then streams the React root into the body. The title and Open Graph tags arrive inside that root. The framework needs the route’s sharing values when it writes the head. [Modelence server source](https://github.com/modelence/modelence/blob/7179f00f12dcee41e532232f5a3336533968245f/packages/modelence/src/viteServer.ts#L162-L182) · [React streaming documents](https://react.dev/reference/react-dom/server/renderToPipeableStream#rendering-a-react-tree-as-html-to-a-nodejs-stream)

Set `page_url` to the full address people share, then run the check from the guide repository.

```sh
curl -fsSL "$page_url" | python3 examples/check-preview-head.py
```

The first declaration for each of `og:title`, `og:type`, `og:image` and `og:url` needs a value in the response head. Run the check on the affected route and one other route after deploying. Compare their titles and page URLs, then open the first image URL and confirm it returns an image. Repeat with the preview service’s user agent if your server varies the HTML. [Open Graph metadata](https://ogp.me/#metadata)

For routes listed in a sitemap, add `--page-url` with the public URL from the sitemap. You can test the staging response against that same public URL before deploying.

```sh
curl -fsSL "$response_url" | python3 examples/check-preview-head.py --page-url "$sitemap_url"
```

By default the check requires one canonical link and an `og:url` that both match the sitemap URL exactly, plus the original Open Graph fields, `og:description`, `og:site_name`, and `twitter:card` in the response head. Open the image URL and test the published link in the apps where people share it to verify the rendered card.

## Verify replacement share artwork

When replacing a default share image, give the new file its own URL. Set `response_url` to a staging or public page and `expected_image` to that page’s intended absolute image URL. Run the check separately for pages with their own artwork.

```sh
curl -fsSL "$response_url" | python3 -I examples/check-preview-head.py --image-url "$expected_image"
```

The check requires explicit Open Graph and Twitter image tags and fails if a second tag still points to the retired file. Combine `--image-url` with `--page-url` to pin the canonical and image in the same run. After publishing, open the declared image to confirm the artwork and check the rendered card in a sharing app.

#### Check a card that omits the site name

Use `--no-site-name` when a page intentionally omits the optional `og:site_name` field. Run it for each public locale and use the image expected for that route. [Open Graph optional metadata](https://ogp.me/#optional).

```sh
curl -fsSL "$response_url" | python3 -I examples/check-preview-head.py \
  --page-url "$sitemap_url" --image-url "$expected_image" --no-site-name
```

The command rejects any site-name tag in the response head, including an empty declaration. It still verifies the canonical, page metadata and both image URLs. Review the localized titles and the rendered artwork separately.

## Choose what to monitor

Use **Set up free monitoring for this site** to start with one project. If both sites need daily insights, compare [Betterloop Pro at US$19 a month](https://betterloopai.com/pricing/from-two-site-review), plus any applicable tax. Pro covers up to five projects and 500,000 monthly events. From either site’s report, **Review Pro for multiple sites** carries that site into signup. After signup, you can choose the upgrade in Billing and set up each monitored site in its own project.

I build Betterloop and Plainer.
