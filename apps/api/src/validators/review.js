import { z } from "zod";

export const reviewSchema = z.object({
  targetId: z.string().min(1),
  targetType: z.enum(["user", "job"]),
  rating: z.number().min(1).max(5),
  comment: z.string().optional()
});