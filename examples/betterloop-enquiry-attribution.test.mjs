import assert from "node:assert/strict";
import test from "node:test";
import { buildEnquiryRecord } from "./betterloop-enquiry-attribution.mjs";

const campaign = "enquiry-pilot";
const postSources = new Map([
  ["institutional-intro", "linkedin"],
  ["working-capital-intro", "facebook"],
]);
const institutional = {
  utm_source: "linkedin",
  utm_medium: "organic_social",
  utm_campaign: campaign,
  utm_content: "institutional-intro",
};
const business = {
  ...institutional,
  utm_source: "facebook",
  utm_content: "working-capital-intro",
};
const approved = { campaign, postSources, attributionApproved: true };
const query = (tags) => new URLSearchParams(tags).toString();

test("stores the exact institutional tags beside a full-length enquiry", () => {
  const message = "a".repeat(2999) + "🌱";
  const form = { client_type: "institution", message };
  assert.deepEqual(buildEnquiryRecord(form, { ...approved, search: query(institutional) }), {
    client_type: "institution",
    message,
    ...institutional,
  });
  assert.equal(form.message, message);
});

test("rejects an over-limit message before building a record", () => {
  assert.throws(
    () => buildEnquiryRecord({ message: "b".repeat(3001) }, approved),
    { name: "RangeError", message: "The enquiry message exceeds 3,000 characters." },
  );
});

test("uses an approved previous touch on an untagged Apply page", () => {
  assert.deepEqual(
    buildEnquiryRecord({ message: "", client_type: "business" }, { ...approved, previous: business }),
    { message: null, client_type: "business", ...business },
  );
});

test("prefers a complete new touch while honoring the submitted enquiry type", () => {
  const record = buildEnquiryRecord({ message: "Test", client_type: "individual" }, {
    ...approved,
    previous: business,
    search: query(institutional) + "&email=fixture%40example.invalid",
  });
  assert.deepEqual(record, { message: "Test", client_type: "individual", ...institutional });
});

test("drops partial, repeated, unknown and source-mismatched tags together", () => {
  const form = { message: "Test" };
  const queries = [
    "utm_source=linkedin",
    query(institutional) + "&utm_source=linkedin",
    query({ ...institutional, utm_content: "fixture@example.invalid" }),
    query({ ...institutional, utm_source: "facebook" }),
    query({ ...institutional, utm_medium: "email" }),
    query({ ...institutional, utm_campaign: "other" }),
  ];
  for (const search of queries) {
    assert.deepEqual(buildEnquiryRecord(form, { ...approved, previous: business, search }), form);
  }
});

test("drops an unknown previous touch and skips capture without separate approval", () => {
  const form = { message: "Test", consent: true, utm_source: "unverified" };
  const plain = { message: "Test", consent: true };
  assert.deepEqual(buildEnquiryRecord(form, {
    ...approved,
    previous: { ...business, utm_content: "unknown-post" },
  }), plain);
  assert.deepEqual(buildEnquiryRecord(form, {
    postSources,
    attributionApproved: true,
    previous: business,
  }), plain);
  assert.deepEqual(buildEnquiryRecord(form, {
    postSources,
    campaign,
    search: query(business),
  }), plain);
});
