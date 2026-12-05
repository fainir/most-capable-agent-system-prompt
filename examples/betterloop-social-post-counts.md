# Compare social posts by landing visits and WhatsApp opens

Give each post a fixed tag. Count arrivals on the landing page and opens of its WhatsApp link as separate actions. Use the results to find which posts send readers as far as the contact link, then check actual messages in your inbox or CRM.

## Tag one landing link per post

Use a landing page on your own site so it can count both actions. Start with three posts while checking the setup. Replace the example domain with the page that already has your contact link.

| Post | Landing link |
| --- | --- |
| Facebook market tour | `https://example.com/rentals?utm_source=facebook&utm_medium=organic-social&utm_campaign=rental-launch&utm_content=market-tour` |
| Facebook weekday list | `https://example.com/rentals?utm_source=facebook&utm_medium=organic-social&utm_campaign=rental-launch&utm_content=weekday-list` |
| TikTok room tour | `https://example.com/rentals?utm_source=tiktok&utm_medium=organic-social&utm_campaign=rental-launch&utm_content=room-tour` |

Use the platform for `utm_source` and the post for `utm_content`. A shared bio link gives you one bio total. Give each post its own destination link where the platform lets you. A post that opens WhatsApp directly needs its own click count from the channel or a link service. [UTM reference](https://support.google.com/analytics/answer/10917952)

## Record the two actions

Save the [campaign events module](betterloop-social-post-events.mjs) with your site’s client code and import `bindCampaignEvents`. Give it your `location.search`, the existing WhatsApp anchor as `link`, a function `analyticsAllowed` that reads the current choice, and `track: (name) => Betterloop.track(name)`.

Initialize the SDK after your analytics permission allows it. Call `recordLanding()` after the SDK is ready, including after a first opt-in. On withdrawal, stop the SDK with `Betterloop.shutdown({ discard: true })` and update the permission read by `analyticsAllowed`. Call `disconnect()` when the page component unmounts. The contact link works either way. The module uses six fixed event names and sends zero custom attributes. Update the fixed map when you change post tags. Keep each generated event name under 24 characters so the SDK preserves the label. [SDK setup](https://betterloopai.com/docs/install#custom-events)

For a local check, open the market-tour link with analytics allowed and press the WhatsApp link once. Expect one `landing_facebook_tour` and one `whatsapp_facebook_tour`. Repeat with analytics off and with an unlisted post value. Both cases should open the contact link, with zero campaign events.

## Save the weekly comparison

[Open the Custom event counts guide](https://betterloopai.com/docs/analytics?utm_source=github&utm_medium=readme&utm_campaign=social_post_counts#custom-event-counts). If you need an account, choose **Set up a free project**. In the project’s Analytics, open **Custom events by name**. It reports the ten most frequent named events over the last seven days. Use a test project for the first check so its six campaign rows fit. For an existing project with more events, check the chart limit before treating a missing row as zero.

Save the counts at the same UTC time each week, then sum the post rows by channel. Sort posts by WhatsApp opens and show the first three. The counts describe actions on the tagged landing page, so repeated opens count again. Use separate columns for landing visits and opens. Use the inbox or CRM for sent messages, qualified enquiries and revenue.

This fictional comparison ranks posts by their combined opens over both weeks.

| Post | Week 1 visits | Week 1 opens | Week 2 visits | Week 2 opens | Total opens |
| --- | ---: | ---: | ---: | ---: | ---: |
| TikTok room tour | 8 | 2 | 7 | 4 | 6 |
| Facebook market tour | 6 | 3 | 5 | 2 | 5 |
| Facebook weekday list | 4 | 1 | 3 | 1 | 2 |

Facebook totals 10 visits and 4 opens in the first week, then 8 visits and 3 opens. TikTok totals 8 visits and 2 opens, then 7 visits and 4 opens.
