import assert from 'node:assert/strict';
import test from 'node:test';

const deliveryBudgetMs = 25_000;
const sendLimitMs = 10_000;

async function withDeadline(milliseconds, operation) {
  let timer;
  const deadline = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error('Notification deadline')), milliseconds);
  });
  try {
    return await Promise.race([deadline, operation()]);
  } finally {
    clearTimeout(timer);
  }
}

async function deliver(receipt, io) {
  const deadline = Date.now() + deliveryBudgetMs;
  let notificationState = 'failed';
  try {
    const message = await withDeadline(deliveryBudgetMs, () => io.prepare(receipt));
    const remaining = deadline - Date.now();
    if (remaining <= 0) throw new Error('Notification deadline');
    await withDeadline(Math.min(sendLimitMs, remaining), () => io.send(message));
    notificationState = 'sent';
  } catch {
    // The stored enquiry remains available to the retry job.
  }
  await io.setNotificationState(receipt, notificationState);
}

async function receive(enquiry, io) {
  const receipt = await io.store(enquiry);
  io.waitUntil(deliver(receipt, io).catch(() => io.recordStateWriteFailure()));
  return { receipt };
}

function rehearsal(t, overrides = {}) {
  t.mock.timers.enable({ apis: ['Date', 'setTimeout'] });
  const rows = new Map();
  const jobs = [];
  const sent = [];
  const failures = [];
  const io = {
    async store(enquiry) {
      rows.set('fake-receipt', { enquiry, status: 'pending' });
      return 'fake-receipt';
    },
    async prepare(id) {
      return { id };
    },
    async send(message) {
      sent.push(message);
    },
    async setNotificationState(id, status) {
      rows.get(id).status = status;
    },
    waitUntil(promise) {
      jobs.push(promise);
    },
    recordStateWriteFailure() {
      failures.push('notification-state-write-failed');
    },
    ...overrides,
  };
  return { io, rows, jobs, sent, failures };
}

test('save and confirm before a held notification', async (t) => {
  const prepared = Promise.withResolvers();
  const f = rehearsal(t, { prepare: () => prepared.promise });
  const { receipt } = await receive('Fictional quote', f.io);
  assert.equal(f.rows.get(receipt).status, 'pending');
  assert.equal(f.jobs.length, 1);
  assert.deepEqual(f.sent, []);

  prepared.resolve({ id: receipt });
  await f.jobs[0];
  assert.deepEqual(f.sent, [{ id: receipt }]);
  assert.equal(f.rows.get(receipt).status, 'sent');
});

test('hanging preparation expires and cannot start a late send', async (t) => {
  const prepared = Promise.withResolvers();
  const f = rehearsal(t, { prepare: () => prepared.promise });
  const { receipt } = await receive('Fictional quote', f.io);
  t.mock.timers.tick(25_000);
  await f.jobs[0];
  assert.equal(f.rows.get(receipt).status, 'failed');

  prepared.resolve({ id: receipt });
  await prepared.promise;
  assert.deepEqual(f.sent, []);
});

test('a slow preparation leaves only the remaining budget for send', async (t) => {
  const sending = Promise.withResolvers();
  const f = rehearsal(t, {
    prepare: () => new Promise(resolve => setTimeout(() => resolve({ id: 'fake-receipt' }), 22_000)),
    send: () => {
      sending.resolve();
      return new Promise(() => {});
    },
  });
  const { receipt } = await receive('Fictional quote', f.io);
  t.mock.timers.tick(22_000);
  await sending.promise;
  t.mock.timers.tick(2_999);
  assert.equal(f.rows.get(receipt).status, 'pending');
  t.mock.timers.tick(1);
  await f.jobs[0];
  assert.equal(f.rows.get(receipt).status, 'failed');
});

test('a fast preparation still leaves only ten seconds for an individual send', async (t) => {
  const sending = Promise.withResolvers();
  const f = rehearsal(t, {
    send: () => {
      sending.resolve();
      return new Promise(() => {});
    },
  });
  const { receipt } = await receive('Fictional quote', f.io);
  await sending.promise;
  t.mock.timers.tick(9_999);
  assert.equal(f.rows.get(receipt).status, 'pending');
  t.mock.timers.tick(1);
  await f.jobs[0];
  assert.equal(f.rows.get(receipt).status, 'failed');
});

test('a refused storage write emits no confirmation or background job', async (t) => {
  const f = rehearsal(t, { store: async () => { throw new Error('Storage unavailable'); } });
  await assert.rejects(receive('Fictional quote', f.io), /Storage unavailable/);
  assert.equal(f.jobs.length, 0);
  assert.equal(f.rows.size, 0);
});

test('a failed status write keeps the saved enquiry and reports the failure', async (t) => {
  const f = rehearsal(t, {
    setNotificationState: async () => { throw new Error('Status unavailable'); },
  });
  const { receipt } = await receive('Fictional quote', f.io);
  await f.jobs[0];
  assert.equal(f.rows.get(receipt).status, 'pending');
  assert.deepEqual(f.failures, ['notification-state-write-failed']);
});
