const { test } = require('node:test');
const assert = require('node:assert/strict');
const { estimate } = require('../site/calculator.js');

test('weekly savings exclude setup and recovery rounds up', () => {
  assert.deepEqual(estimate(120, 20, 10, 240), { weekly: 30, saved: 90, weeks: 3 });
  assert.equal(estimate(120, 20, 10, 180).weeks, 2);
});

test('break-even and extra work cannot repay a positive setup cost', () => {
  assert.deepEqual(estimate(30, 20, 10, 240), { weekly: 30, saved: 0, weeks: null });
  assert.deepEqual(estimate(30, 20, 50, 240), { weekly: 70, saved: -40, weeks: null });
});

test('no setup and boundary inputs', () => {
  assert.deepEqual(estimate(0, 0, 0, 0), { weekly: 0, saved: 0, weeks: 0 });
  assert.deepEqual(estimate(0, 9999, 9999, 0), { weekly: 19998, saved: -19998, weeks: 0 });
  assert.equal(estimate(1, 0, 0, 9999).weeks, 9999);
});

test('invalid or missing fields never produce an estimate', () => {
  for (const value of [NaN, Infinity, undefined, '', -1, 0.5, 10000]) {
    for (let i = 0; i < 4; i++) {
      const values = [120, 20, 10, 240];
      values[i] = value;
      assert.equal(estimate(...values), null);
    }
  }
});
