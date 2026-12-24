'use strict';

var test = require('node:test');
var assert = require('node:assert/strict');
var inventory = require('../lib/inventory');
var orders = require('../lib/orders');

function product(stock, reserved) {
  return {
    id: 7,
    sku: 'SKU-7',
    name: 'Widget',
    hsn: '1234',
    price: 10,
    stock: stock,
    reserved: reserved || 0
  };
}

function lineItem(p, qty) {
  return {
    id: p.id,
    sku: p.sku,
    name: p.name,
    hsn: p.hsn,
    price: p.price,
    qty: qty
  };
}

test('inventory.check allows buying exactly the remaining sellable quantity', function () {
  var p = product(4, 3);
  assert.deepEqual(inventory.check([p], [lineItem(p, 1)]), { ok: true });
});

test('CURRENT BEHAVIOUR: check rejects quantities above sellable stock', function () {
  var p = product(1, 0);
  assert.deepEqual(inventory.check([p], [lineItem(p, 2)]), {
    ok: false,
    msg: 'Widget is out of stock (1 sellable available)'
  });
});

test('CURRENT BEHAVIOUR: check counts stock minus reservations as sellable', function () {
  var p = product(4, 3);
  assert.deepEqual(inventory.check([p], [lineItem(p, 2)]), {
    ok: false,
    msg: 'Widget is out of stock (1 sellable available)'
  });
});

test('CURRENT BEHAVIOUR: check accepts a zero quantity when stock is sellable', function () {
  var p = product(1, 0);
  assert.deepEqual(inventory.check([p], [lineItem(p, 0)]), { ok: true });
});

test('orders.cancel restores deducted order stock exactly once', function () {
  var p = product(5, 2);
  var item = lineItem(p, 1);
  var db = {
    products: [p],
    orders: [{ id: 102, status: 'pending', paymentMode: 'cash', items: [item], total: 10 }]
  };

  inventory.reserve(db.products, db.orders[0].items);
  assert.deepEqual({ stock: p.stock, reserved: p.reserved }, { stock: 4, reserved: 2 });
  assert.equal(orders.cancel(db, 102, 'test cancellation').ok, true);
  assert.deepEqual({ stock: p.stock, reserved: p.reserved }, { stock: 5, reserved: 2 });
  assert.equal(orders.cancel(db, 102, 'repeat cancellation').ok, false);
  assert.deepEqual({ stock: p.stock, reserved: p.reserved }, { stock: 5, reserved: 2 });
});
