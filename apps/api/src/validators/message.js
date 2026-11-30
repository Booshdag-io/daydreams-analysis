import { z } from "zod";

export const messageSchema = z.object({
  recipientId: z.string().min(1),
  content: z.string().min(1),
  jobId: z.string().optional()
});