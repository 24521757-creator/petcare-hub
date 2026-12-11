import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const collection = JSON.parse(fs.readFileSync(new URL('./API-02_Products_Stock.postman_collection.json', import.meta.url), 'utf8'));
const requests = collection.item.flatMap((folder) => folder.item);

function runScript(lines, result, statusCode = 200) {
  let nextRequest = 'continue';
  const failures = [];
  const pm = {
    response: {
      json: () => result,
      code: statusCode,
      to: { have: { status: (expected) => assert.equal(statusCode, expected) } },
    },
    collectionVariables: { set: () => {} },
    execution: { setNextRequest: (value) => { nextRequest = value; } },
    test: (_name, check) => { try { check(); } catch (error) { failures.push(error); } },
    expect: (actual) => ({ to: {
      eql: (expected) => assert.deepEqual(actual, expected),
      be: {
        above: (minimum) => assert.ok(actual > minimum),
        get undefined() { assert.equal(actual, undefined); },
      },
    } }),
  };
  vm.runInNewContext(lines.join('\n'), { pm, console: { log: () => {} } });
  return { nextRequest, failures };
}

function runResponseScript(prefix, result) {
  const request = requests.find((item) => item.name.startsWith(prefix));
  assert.ok(request, `Missing request ${prefix}`);
  return runScript(request.event[0].script.exec, result);
}

test('multiple warehouses stop the demo before inventory changes', () => {
  const result = runResponseScript('02 ', { result: [
    { lot_stock_id: [1, 'WH1/Stock'] },
    { lot_stock_id: [2, 'WH2/Stock'] },
  ] });
  assert.equal(result.nextRequest, null);
});

test('a failed price write stops before any stock write', () => {
  const result = runResponseScript('07 ', { result: false });
  assert.equal(result.nextRequest, null);
});

test('a failed stock write stops before applying inventory', () => {
  const result = runResponseScript('08 ', { error: { message: 'access denied' } });
  assert.equal(result.nextRequest, null);
});

test('a template with two variants stops before price change', () => {
  const result = runResponseScript('03b ', { result: 2 });
  assert.equal(result.nextRequest, null);
});

test('a non-storable product stops before stock changes', () => {
  const result = runResponseScript('03 ', { result: [
    { id: 1, default_code: 'ONE', product_tmpl_id: [10, 'Single'], is_storable: false },
  ] });
  assert.equal(result.nextRequest, null);
});

test('an inventory application error stops the rest of the demo', () => {
  const result = runResponseScript('09 ', { error: { message: 'inventory rejected' } });
  assert.equal(result.nextRequest, null);
});

for (const [prefix, id] of [['09 ', 9], ['15 ', 15]]) {
  test(`${prefix} accepts the Odoo 19 success response without result`, () => {
    const result = runResponseScript(prefix, { jsonrpc: '2.0', id });
    assert.equal(result.nextRequest, 'continue');
    assert.equal(result.failures.length, 0);
  });

  test(`${prefix} stops when Odoo returns an inventory conflict wizard`, () => {
    const result = runResponseScript(prefix, { jsonrpc: '2.0', id, result: { res_model: 'stock.inventory.conflict' } });
    assert.equal(result.nextRequest, null);
    assert.notEqual(result.failures.length, 0);
  });

  test(`${prefix} stops on an unrelated JSON-RPC response`, () => {
    const result = runResponseScript(prefix, { jsonrpc: '2.0', id: id + 1 });
    assert.equal(result.nextRequest, null);
  });
}

test('a JSON-RPC error during preflight stops before later writes', () => {
  const result = runScript(collection.event[0].script.exec, { error: { message: 'read denied' } });
  assert.equal(result.nextRequest, null);
});
