import assert from 'node:assert/strict';
import test from 'node:test';

const publicPages = new Set(['/', '/services', '/contact']);

function makePreview() {
  const events = [];
  let route;
  let permitted = false;
  let viewed = false;
  let formStarted = false;
  let submission = null;

  const emit = (event) => events.push({ event, route });

  function visit(pathname, permission) {
    if (route !== pathname) {
      route = pathname;
      viewed = false;
      formStarted = false;
      submission = null;
    }
    const privacySignal = permission?.gpc;
    permitted = publicPages.has(route)
      && permission?.consent === true
      && (privacySignal === undefined || privacySignal === false);
    if (!permitted) {
      submission = null;
      return;
    }
    if (!viewed) {
      viewed = true;
      emit('page_view');
    }
  }

  function openContact(cta) {
    if (permitted && cta === 'open_contact') emit('contact_cta');
  }

  function startLead() {
    if (permitted && route === '/contact' && !formStarted) {
      formStarted = true;
      emit('lead_form_started');
    }
  }

  function beginSubmission() {
    if (!permitted || route !== '/contact') return null;
    startLead();
    submission ??= Symbol('lead attempt');
    return submission;
  }

  function finishSubmission(attempt, succeeded) {
    if (submission === null || submission !== attempt) return;
    submission = null;
    if (succeeded === true) emit('lead_submitted');
  }

  return { events, visit, openContact, startLead, beginSubmission, finishSubmission };
}

const allowed = { consent: true };

test('hydration, repeated renders and a query change give one view of each resolved page', () => {
  const preview = makePreview();
  preview.visit('/', allowed);
  preview.visit('/', allowed);
  preview.visit('/services', allowed);
  preview.visit(new URL('https://example.test/services?utm_campaign=demo#details').pathname, allowed);
  assert.deepEqual(preview.events, [
    { event: 'page_view', route: '/' },
    { event: 'page_view', route: '/services' },
  ]);
});

test('a later navigation back to a public page records a new view', () => {
  const preview = makePreview();
  for (const path of ['/services', '/contact', '/services']) preview.visit(path, allowed);
  assert.deepEqual(preview.events.map(({ route }) => route), ['/services', '/contact', '/services']);
});

test('denial and Global Privacy Control suppress the sample events', () => {
  for (const permission of [{ consent: false }, { consent: true, gpc: true }]) {
    const preview = makePreview();
    preview.visit('/contact', permission);
    preview.startLead();
    preview.openContact('open_contact');
    assert.equal(preview.beginSubmission(), null);
    assert.deepEqual(preview.events, []);
  }
});

test('missing or malformed permission options leave measurement off', () => {
  const preview = makePreview();
  const malformedGpc = ['true', 'false', 0, null, {}].map((gpc) => ({ consent: true, gpc }));
  for (const invalid of [undefined, null, false, { consent: 'yes' }, ...malformedGpc]) {
    preview.visit('/contact', invalid);
    assert.equal(preview.beginSubmission(), null);
  }
  assert.deepEqual(preview.events, []);
});

test('giving consent measures the current view without replaying earlier routes', () => {
  const preview = makePreview();
  preview.visit('/');
  preview.visit('/contact');
  preview.visit('/contact', allowed);
  preview.visit('/contact', allowed);
  assert.deepEqual(preview.events, [{ event: 'page_view', route: '/contact' }]);
});

test('private routes and raw URLs never enter the permitted route set', () => {
  const preview = makePreview();
  for (const path of ['/admin', '/auth', '/pay', '/api/leads', '/contact?email=case@example.test']) {
    preview.visit(path, allowed);
    preview.openContact('open_contact');
    assert.equal(preview.beginSubmission(), null);
  }
  assert.deepEqual(preview.events, []);
});

test('the CTA emits a fixed event and ignores arbitrary labels', () => {
  const preview = makePreview();
  preview.visit('/services', allowed);
  preview.openContact('case@example.test');
  preview.openContact('open_contact');
  assert.deepEqual(preview.events, [
    { event: 'page_view', route: '/services' },
    { event: 'contact_cta', route: '/services' },
  ]);
});

test('a failed request and a replay of the successful callback add no conversions', () => {
  const preview = makePreview();
  preview.visit('/contact', allowed);
  preview.startLead();
  preview.startLead();
  const rejected = preview.beginSubmission();
  preview.finishSubmission(rejected, false);
  const accepted = preview.beginSubmission();
  assert.equal(preview.beginSubmission(), accepted);
  preview.finishSubmission(accepted, true);
  preview.finishSubmission(accepted, true);
  assert.deepEqual(preview.events, [
    { event: 'page_view', route: '/contact' },
    { event: 'lead_form_started', route: '/contact' },
    { event: 'lead_submitted', route: '/contact' },
  ]);
});

test('a late response after leaving the form adds no conversion', () => {
  const preview = makePreview();
  preview.visit('/contact', allowed);
  const attempt = preview.beginSubmission();
  preview.visit('/auth', allowed);
  preview.visit('/contact', allowed);
  preview.finishSubmission(attempt, true);
  assert.deepEqual(preview.events.map(({ event }) => event), [
    'page_view', 'lead_form_started', 'page_view',
  ]);
});

test('a late response after consent withdrawal adds no conversion', () => {
  const preview = makePreview();
  preview.visit('/contact', allowed);
  const attempt = preview.beginSubmission();
  preview.visit('/contact');
  preview.visit('/contact', allowed);
  preview.finishSubmission(attempt, true);
  assert.deepEqual(preview.events.map(({ event }) => event), ['page_view', 'lead_form_started']);
});
