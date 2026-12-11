const campaignKeys = ["utm_source", "utm_medium", "utm_campaign", "utm_content"];

export function buildEnquiryRecord(
  fields,
  { search = "", previous = null, postSources, campaign, attributionApproved = false } = {},
) {
  const message = String(fields.message ?? "").trim();
  if (Array.from(message).length > 3000) {
    throw new RangeError("The enquiry message exceeds 3,000 characters.");
  }
  const record = { ...fields, message: message || null };
  for (const key of campaignKeys) delete record[key];
  if (attributionApproved !== true) return record;

  const params = new URLSearchParams(search);
  const hasCampaignQuery = campaignKeys.some((key) => params.has(key));
  if (hasCampaignQuery && campaignKeys.some((key) => params.getAll(key).length !== 1)) {
    return record;
  }

  const tags = Object.fromEntries(campaignKeys.map((key) => [
    key, hasCampaignQuery ? params.get(key) : previous?.[key],
  ]));
  if (
    !campaignKeys.every((key) => typeof tags[key] === "string" && tags[key].length > 0) ||
    tags.utm_campaign !== campaign ||
    tags.utm_medium !== "organic_social" ||
    postSources?.get(tags.utm_content) !== tags.utm_source
  ) {
    return record;
  }

  return { ...record, ...tags };
}
