import { z } from "zod";

export const paymentSchema = z.object({
  amount: z.number().positive(),
  currency: z.string().default("USD"),
  method: z.enum(["stripe", "paypal", "crypto"])
});