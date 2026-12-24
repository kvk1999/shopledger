var test = require('node:test');
var assert = require('node:assert/strict');
var orders = require('../lib/orders');
var dates = require('../lib/dates');
var ledger = require('../lib/ledger');

test('orders.list returns mixed-format dates newest first', function () {
  var db = { orders: [
    { id: 1, date: '15/03/2022' },
    { id: 2, date: '30/01/2022' },
    { id: 3, date: '28/12/2021' }
  ] };
  assert.deepEqual(orders.list(db).map(function (o) { return o.date; }), [
    '15/03/2022', '30/01/2022', '28/12/2021'
  ]);
});

test('orders.list applies inclusive ISO date filters against DD/MM/YYYY orders', function () {
  var db = { orders: [
    { id: 1, date: '15/03/2022' },
    { id: 2, date: '30/01/2022' },
    { id: 3, date: '28/12/2021' }
  ] };
  assert.deepEqual(orders.list(db, { from: '2022-01-01', to: '2022-03-31' }).map(function (o) { return o.date; }), [
    '15/03/2022', '30/01/2022'
  ]);
});

test('dates.normalizeDateKey creates a sortable ISO key for supported date formats', function () {
  assert.equal(dates.normalizeDateKey('2022-03-15'), '2022-03-15');
  assert.equal(dates.normalizeDateKey(' 15/03/2022 '), '2022-03-15');
  assert.equal(dates.normalizeDateKey('2022-3-5'), '2022-03-05');
  assert.equal(dates.normalizeDateKey(''), '');
});

function customerDb() {
  return {
    nextSettlementId: 501,
    customers: [{ id: 1, name: 'Meera', openingBalance: 0, totalBilled: 2432.01, totalSettled: 1200 }],
    settlements: []
  };
}

test('CURRENT BEHAVIOUR: numeric settlement updates totals and balance correctly', function () {
  var db = customerDb();
  var result = ledger.recordSettlement(db, 1, 500, 'cash');
  assert.equal(result.ok, true);
  assert.equal(result.customer.totalSettled, 1700);
  assert.equal(result.customer.balance, 732.01);
  assert.equal(result.settlement.amount, 500);
});

test('string settlement is converted before updating totals and balance', function () {
  var db = customerDb();
  var result = ledger.recordSettlement(db, 1, '500', 'cash');
  assert.equal(result.ok, true);
  assert.equal(result.customer.totalSettled, 1700);
  assert.equal(result.customer.balance, 732.01);
  assert.equal(result.settlement.amount, 500);
});

test('CURRENT BEHAVIOUR: zero and negative settlement amounts are rejected', function () {
  for (var i = 0; i < [0, -1].length; i++) {
    var amount = [0, -1][i];
    var result = ledger.recordSettlement(customerDb(), 1, amount, 'cash');
    assert.equal(result.ok, false);
    assert.equal(result.error, 'Settlement amount must be greater than zero');
  }
});

test('non-numeric settlement amount is rejected without changing customer totals', function () {
  var db = customerDb();
  var result = ledger.recordSettlement(db, 1, 'oops', 'cash');
  assert.equal(result.ok, false);
  assert.equal(result.customer, undefined);
  assert.equal(db.customers[0].totalSettled, 1200);
  assert.equal(db.settlements.length, 0);
});

test('orders.list sorts newest first by real date and applies inclusive ISO date filters', function () {
  var db = { orders: [
    { id: 1, date: '15/03/2022' },
    { id: 2, date: '30/01/2022' },
    { id: 3, date: '28/12/2021' }
  ] };
  assert.deepEqual(orders.list(db).map(function (o) { return o.date; }), [
    '15/03/2022', '30/01/2022', '28/12/2021'
  ]);
  assert.deepEqual(orders.list(db, { from: '2022-01-01', to: '2022-03-31' }).map(function (o) { return o.date; }), [
    '15/03/2022', '30/01/2022'
  ]);
});

test('ledger.recordSettlement coerces numeric strings and rejects invalid amounts', function () {
  var db = customerDb();
  var result = ledger.recordSettlement(db, 1, '500', 'cash');
  assert.equal(result.ok, true);
  assert.equal(result.customer.totalSettled, 1700);
  assert.equal(result.customer.balance, 732.01);
  assert.equal(result.settlement.amount, 500);

  for (var i = 0; i < [0, -1, 'oops'].length; i++) {
    var invalid = ledger.recordSettlement(customerDb(), 1, [0, -1, 'oops'][i], 'cash');
    assert.equal(invalid.ok, false);
  }
});
