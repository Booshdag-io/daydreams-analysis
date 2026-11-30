import { ok } from "./utils.js";
import { createPaymentIntent } from "./paymentService.js";

export async function createPayment(req, res) {
  try {
    const result = await createPaymentIntent(req.body);
    return ok(res, result, 201);
  } catch (error) {
    return res.status(400).json({
      error: error.message,
    });
  }
}