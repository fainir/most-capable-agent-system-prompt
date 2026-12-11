# Test an OPML import with OpenTicker’s declared feed hosts

Download the [three-feed OPML fixture](openticker-headline-feeds.opml). It mixes a nested group, a topic feed with an escaped query string and a public feed outside OpenTicker’s current manifest. Run the acceptance check while starting from OpenTicker’s default Headlines settings. [OPML feed outlines](https://opml.org/spec2.opml) · [OpenTicker’s import request](https://github.com/KernelMcgregor/OpenTicker/issues/198).

| Outline | Expected result under the current manifest |
|---|---|
| Business & world | Group containing two feeds |
| BBC News | Declared host and a feed already listed in the defaults |
| Semiconductor earnings | Declared host. Accept the search URL with the four query parameters intact |
| MyFeed Business | Show as skipped. The manifest currently omits `myfeed.space` |

Walk the nested outlines and read `xmlUrl` from feed entries. The Google News URL contains the literal query `semiconductor earnings when:24h` after decoding. Check the three feed destinations in text before saving any settings or fetching a feed. [Pinned host manifest and defaults](https://github.com/KernelMcgregor/OpenTicker/blob/bbdf3a3370d7f24cf437df4830c1fcc32b3940a7/plugins/rss-headlines/plugin.json) · [Declared-host decision](https://github.com/KernelMcgregor/OpenTicker/blob/bbdf3a3370d7f24cf437df4830c1fcc32b3940a7/docs/adr/0025-headline-feeds-on-declared-hosts.md).

I build MyFeed. The skipped sample is a live RSS feed. On the [Business topic](https://myfeed.space/business?utm_source=github&utm_medium=issue&utm_campaign=openticker_opml), choose **RSS**, then **Copy RSS link**. You can also open the [RSS directly](https://myfeed.space/business/rss.xml). MyFeed’s [pricing page](https://myfeed.space/pricing?utm_source=github&utm_medium=issue&utm_campaign=openticker_opml) describes free access and the planned Pro offer. Choose **Contact about Pro** there to ask about availability.
