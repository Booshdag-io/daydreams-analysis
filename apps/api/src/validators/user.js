import { z } from "zod";

export const updateUserSchema = z.object({
  name: z.string().optional(),
  avatar: z.string().optional(),
  skills: z.array(z.string()).optional(),
  bio: z.string().optional()
});