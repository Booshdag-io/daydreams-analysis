import { z } from "zod";

export const proposalSchema = z.object({
  jobId: z.string().min(1),
  coverLetter: z.string().min(50),
  proposedAmount: z.number().positive(),
  estimatedDuration: z.number().positive(),
  skills: z.array(z.string()).optional()
});