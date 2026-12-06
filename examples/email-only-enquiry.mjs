import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { test } from 'node:test';

const staffSender = 'Forms <forms@example.test>';
const staffInbox = 'staff@example.test';

async function submitEnquiry(fields, { key, overLimit = false, mailer }) {
  if (!fields || typeof fields !== 'object' || Array.isArray(fields)) {
    return { state: 'invalid', errors: { form: 'Send the enquiry fields together.' } };
  }
  if (fields.website) return { state: 'ignored' };
  if (overLimit) return { state: 'limited' };

  const name = typeof fields.name === 'string' ? fields.name.trim() : '';
  const email = typeof fields.email === 'string' ? fields.email.trim() : '';
  const message = typeof fields.message === 'string' ? fields.message.trim() : '';
  const errors = {};
  if (!name || name.length > 100) errors.name = 'Enter a name of up to 100 characters.';
  if (email.length > 254 ||
      !/^[a-z0-9.!#$%&'*+/=?^_{\x60|}~-]{1,64}@[a-z0-9-]+(?:\.[a-z0-9-]+)+$/i.test(email)) {
    errors.email = 'Enter a valid reply address.';
  }
  if (!message || message.length > 3000) errors.message = 'Enter a message of up to 3,000 characters.';
  if (Object.keys(errors).length) return { state: 'invalid', errors };
  if (typeof key !== 'string' || !/^[a-z0-9-]{1,80}$/i.test(key)) {
    return { state: 'invalid', errors: { form: 'Reload the form and try again.' } };
  }

  try {
    const { data, error } = await mailer.send({
      from: staffSender,
      to: staffInbox,
      replyTo: email,
      subject: 'Website enquiry',
      text: name + '\n\n' + message,
    }, { idempotencyKey: 'website-enquiry/' + key });
    if (error?.name === 'invalid_idempotent_request') return { state: 'changed' };
    if (data?.id && !error) return { state: 'accepted' };
  } catch {
    return { state: 'unknown' };
  }
  return { state: 'unknown' };
}

// This state belongs to the simulated provider. The application stores no enquiry.
function recordingMailer({ timeoutAfterAcceptance = false, accept = true } = {}) {
  const receipts = new Map();
  const attempts = [];
  return {
    receipts,
    attempts,
    async send(payload, { idempotencyKey }) {
      attempts.push(idempotencyKey);
      if (!accept) return { error: { name: 'provider_unavailable' } };
      const existing = receipts.get(idempotencyKey);
      if (existing) {
        if (JSON.stringify(existing.payload) !== JSON.stringify(payload)) {
          return { error: { name: 'invalid_idempotent_request' } };
        }
        return { data: { id: existing.id } };
      }
      const id = 'fake-email-' + (receipts.size + 1);
      receipts.set(idempotencyKey, { payload, id });
      if (timeoutAfterAcceptance) throw new Error('Fixture timed out after acceptance');
      return { data: { id } };
    },
  };
}

const valid = { name: 'Pat Example', email: 'visitor@example.test', message: 'I would like a quote.' };

test('the configured sender and staff inbox stay fixed, with the visitor as Reply-To', async () => {
  const mailer = recordingMailer();
  const result = await submitEnquiry({ ...valid, to: 'other@example.test' }, { key: randomUUID(), mailer });

  assert.equal(result.state, 'accepted');
  assert.deepEqual([...mailer.receipts.values()].map(({ payload }) => payload), [{
    from: staffSender,
    to: staffInbox,
    replyTo: valid.email,
    subject: 'Website enquiry',
    text: 'Pat Example\n\nI would like a quote.',
  }]);
});

test('invalid fields and a missing request key never reach the provider', async () => {
  const mailer = recordingMailer();
  const result = await submitEnquiry({ email: 'bad-address' }, { key: randomUUID(), mailer });

  assert.equal(result.state, 'invalid');
  assert.deepEqual(Object.keys(result.errors), ['name', 'email', 'message']);
  assert.equal((await submitEnquiry(valid, { mailer })).state, 'invalid');
  assert.equal(mailer.attempts.length, 0);
});

test('missing or malformed request bodies return a form error', async () => {
  const mailer = recordingMailer();
  const key = randomUUID();
  for (const fields of [undefined, null, [], 42, 'not an enquiry']) {
    assert.deepEqual(await submitEnquiry(fields, { key, mailer }), {
      state: 'invalid',
      errors: { form: 'Send the enquiry fields together.' },
    });
  }
  assert.equal(mailer.attempts.length, 0);
});

test('field length limits accept the boundary and reject oversized values', async () => {
  const mailer = recordingMailer();
  const key = randomUUID();
  const domain = ['a'.repeat(63), 'b'.repeat(63), 'c'.repeat(56), 'test'].join('.');
  const boundary = { name: 'A'.repeat(100), email: 'a'.repeat(64) + '@' + domain, message: 'A'.repeat(3000) };
  assert.equal(boundary.email.length, 254);
  assert.equal((await submitEnquiry(boundary, { key, mailer })).state, 'accepted');
  const oversized = { name: boundary.name + 'Z', email: boundary.email + 'z', message: boundary.message + 'Z' };
  const result = await submitEnquiry(oversized, { key: randomUUID(), mailer });
  assert.equal(result.state, 'invalid');
  assert.deepEqual(Object.keys(result.errors), ['name', 'email', 'message']);
  assert.equal(mailer.attempts.length, 1);
});

test('a honeypot or a rate-limit decision prevents the mail call', async () => {
  const mailer = recordingMailer();
  const key = randomUUID();

  assert.equal((await submitEnquiry({ ...valid, website: 'spam' }, { key, mailer })).state, 'ignored');
  assert.equal((await submitEnquiry(valid, { key, overLimit: true, mailer })).state, 'limited');
  assert.equal(mailer.attempts.length, 0);
});

test('a provider failure leaves the result unknown and produces no receipt', async () => {
  const mailer = recordingMailer({ accept: false });

  assert.equal((await submitEnquiry(valid, { key: randomUUID(), mailer })).state, 'unknown');
  assert.equal(mailer.attempts.length, 1);
  assert.equal(mailer.receipts.size, 0);
});

test('retrying an identical enquiry after a lost acknowledgement produces one receipt', async () => {
  const mailer = recordingMailer({ timeoutAfterAcceptance: true });
  const key = randomUUID();

  assert.equal((await submitEnquiry(valid, { key, mailer })).state, 'unknown');
  assert.equal((await submitEnquiry(valid, { key, mailer })).state, 'accepted');
  assert.deepEqual(mailer.attempts, ['website-enquiry/' + key, 'website-enquiry/' + key]);
  assert.equal(mailer.receipts.size, 1);
});

test('edited content cannot reuse the first accepted key', async () => {
  const mailer = recordingMailer();
  const key = randomUUID();
  const edited = { ...valid, message: 'Can I also ask about delivery?' };

  assert.equal((await submitEnquiry(valid, { key, mailer })).state, 'accepted');
  assert.equal((await submitEnquiry(edited, { key, mailer })).state, 'changed');
  assert.equal(mailer.receipts.size, 1);
  assert.equal((await submitEnquiry(edited, { key: randomUUID(), mailer })).state, 'accepted');
  assert.equal(mailer.receipts.size, 2);
});
