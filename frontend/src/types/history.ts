import { z } from 'zod'

/** One row of GET /api/predictions (Java backend, MySQL, camelCase). */
export const storedPredictionSchema = z.object({
  id: z.number().int(),
  city: z.string(),
  country: z.string(),
  forecastTime: z.string(),
  generatedAt: z.string(),
  horizon: z.number().int(),
  model: z.string(),
  variable: z.string(),
  predictedValue: z.number(),
})

export const storedPredictionsSchema = z.array(storedPredictionSchema)

export type StoredPrediction = z.infer<typeof storedPredictionSchema>
