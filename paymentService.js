import Stripe from "stripe";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY || "sk_test_placeholder", {
  apiVersion: "2024-04-10",
});

export async function createPaymentIntent(payload) {
  const { amount, currency = "usd", metadata = {} } = payload;

  if (!amount || typeof amount !== "number" || amount <= 0) {
    throw new Error("Invalid amount: must be a positive number");
  }

  const paymentIntent = await stripe.paymentIntents.create({
    amount: Math.round(amount * 100),
    currency,
    metadata,
    automatic_payment_methods: { enabled: true },
  });

  return {
    paymentId: paymentIntent.id,
    clientSecret: paymentIntent.client_secret,
    amount: payload.amount,
    currency,
    provider: "stripe",
  };
}