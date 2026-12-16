const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { runInNewContext } = require('node:vm');

test('page wiring with a minimal DOM stub (no browser or layout)', async () => {
  const read = file => readFileSync(join(__dirname, '../site', file), 'utf8');
  const html = read('index.html');
  assert.match(html, /<script defer src="\.\/calculator\.js"><\/script>/);
  assert.match(html, /href="\.\/style\.css"/);
  assert.ok(read('style.css').length > 0);
  const nodes = new Map();
  for (const [, id] of html.matchAll(/ id="([^"]+)"/g)) {
    assert.ok(!nodes.has(id), id);
    nodes.set(id, { style: {} });
  }
  const form = nodes.get('inputs');
  const events = {};
  form.addEventListener = (type, listener) => { events[type] = listener; };
  form.elements = {};
  for (const [, name, value] of html.matchAll(/<input name="(\w+)"[^>]* value="(\d+)"/g)) {
    form.elements[name] = { valueAsNumber: Number(value) };
  }

  const document = { getElementById: id => nodes.get(id) };
  runInNewContext(read('calculator.js'), { document, setTimeout });
  assert.equal(nodes.get('minutes').textContent, '90');
  assert.equal(nodes.get('weeks').textContent, '3 週間');
  assert.equal(nodes.get('autoBar').style.width, '25%');

  const repair = form.elements.repair;
  repair.valueAsNumber = 140;
  events.input();
  assert.equal(nodes.get('outcome').textContent, '増える作業時間');
  assert.equal(nodes.get('minutes').textContent, '40');
  assert.equal(nodes.get('weeks').textContent, '回収できません');
  repair.valueAsNumber = NaN;
  events.input();
  assert.equal(nodes.get('results').hidden, true);
  assert.equal(nodes.get('error').hidden, false);

  events.reset();
  repair.valueAsNumber = 10;
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(nodes.get('error').hidden, true);
  assert.equal(nodes.get('results').hidden, false);
  assert.equal(nodes.get('minutes').textContent, '90');
});
