import test from "node:test";
import assert from "node:assert/strict";
import { createPaymentIntent } from "./paymentService.js";

test("createPaymentIntent validates amount", async () => {
  const result = await createPaymentIntent({ amount: 10.50, currency: "usd" });
  assert.ok(result.paymentId);
  assert.ok(result.clientSecret);
  assert.equal(result.amount, 10.50);
  assert.equal(result.currency, "usd");
  assert.equal(result.provider, "stripe");
});

test("createPaymentIntent throws for invalid amount", async () => {
  await assert.rejects(
    () => createPaymentIntent({ amount: 0 }),
    /Invalid amount/
  );
  
  await assert.rejects(
    () => createPaymentIntent({ amount: -5 }),
    /Invalid amount/
  );
});