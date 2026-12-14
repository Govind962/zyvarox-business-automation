'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { safeText, selectNewRows } = require('./sync.js');
const { events } = require('./sample.json');

test('Repeated import preserves follow-up status and notes', () => {
  const quotes = selectNewRows('quote', [], events);
  assert.equal(quotes.length, 10);
  quotes[0].status = 'Contacted';
  quotes[0].notes = 'Callback booked';
  assert.deepEqual(selectNewRows('quote', quotes, events), []);
  assert.equal(quotes[0].status, 'Contacted');
  assert.equal(quotes[0].notes, 'Callback booked');
});

test('A reference may be shared across forms, but not within one form', () => {
  const jobs = selectNewRows('careers', [], events);
  const quotes = selectNewRows('quote', [], events);
  assert.equal(jobs.length, 3);
  assert.equal(jobs[0].reference, quotes[0].reference);
  assert.deepEqual(quotes.filter(row => row.reference === 'REF-E').map(r => r.id), ['Q05']);
});

test('Blank references do not merge unrelated records', () => {
  assert.equal(selectNewRows('quote', [], events).filter(r => !r.reference).length, 2);
});

test('Flagged submissions stay visible for review', () => {
  const quotes = selectNewRows('quote', [], events);
  assert.deepEqual(quotes.filter(r => r.status === 'Needs review').map(r => r.id), ['Q04']);
});

test('Missing IDs fail before any rows can be appended', () => {
  assert.throws(() => selectNewRows('quote', [], [{ form: 'quote', id: '' }]), /Missing/);
});

test('Spreadsheet values retain ordinary text and escape formulas', () => {
  assert.equal(safeText('नमस्ते'), 'नमस्ते');
  assert.equal(safeText('=1+1'), "'=1+1");
  assert.throws(() => safeText('x'.repeat(10001)), /length/);
});
