import type { z } from 'zod'
import { ApiError } from './ApiError'

/** Validates an API payload against a Zod schema and throws a typed ApiError if it does not match. */
export function parseResponse<S extends z.ZodType>(schema: S, data: unknown, label: string): z.infer<S> {
  const result = schema.safeParse(data)
  if (!result.success) {
    const details = result.error.issues
      .slice(0, 5)
      .map((issue) => `${issue.path.join('.') || '(root)'}: ${issue.message}`)
      .join('; ')
    throw new ApiError('invalid-response', `The ${label} response does not have the expected structure.`, {
      details,
    })
  }
  return result.data
}
