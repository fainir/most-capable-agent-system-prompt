const postNames = new Map([
  ["facebook:market-tour", "facebook_tour"],
  ["facebook:weekday-list", "facebook_list"],
  ["tiktok:room-tour", "tiktok_room"],
]);

export function bindCampaignEvents({ search, link, analyticsAllowed, track }) {
  const tags = new URLSearchParams(search);
  const campaign = tags.get("utm_campaign");
  const medium = tags.get("utm_medium");
  const post = campaign === "rental-launch" && medium === "organic-social"
    ? postNames.get(`${tags.get("utm_source")}:${tags.get("utm_content")}`)
    : undefined;
  let countedLanding = false;

  function recordLanding() {
    if (countedLanding || !post || analyticsAllowed() !== true) return;
    track(`landing_${post}`);
    countedLanding = true;
  }

  function recordOpen() {
    if (post && analyticsAllowed() === true) track(`whatsapp_${post}`);
  }

  link.addEventListener("click", recordOpen);
  return { recordLanding, disconnect: () => link.removeEventListener("click", recordOpen) };
}
