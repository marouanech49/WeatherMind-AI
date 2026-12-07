import { z } from 'zod'

/**
 * Only these fields are read from GET /api/users; Zod drops every other field,
 * so a password hash returned by the backend can never reach the UI.
 * The exact response of the backend has not been verified yet.
 */
export const userSchema = z.object({
  id: z.union([z.number(), z.string()]).optional(),
  username: z.string(),
  email: z.string(),
})

export const usersSchema = z.array(userSchema)

export type User = z.infer<typeof userSchema>

export const registrationSchema = z.object({
  username: z
    .string()
    .trim()
    .min(3, 'Username must have at least 3 characters.')
    .max(30, 'Username must have at most 30 characters.')
    .regex(/^[A-Za-z0-9._-]+$/, 'Use letters, digits, dots, hyphens or underscores only.'),
  email: z.string().trim().pipe(z.email('Enter a valid email address.')),
  password: z
    .string()
    .min(8, 'Password must have at least 8 characters.')
    .max(128, 'Password must have at most 128 characters.'),
})

export type RegistrationForm = z.infer<typeof registrationSchema>
