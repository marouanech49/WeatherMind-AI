import { z } from 'zod'

/** Response of GET /api/python/predictions (proxied FastAPI, snake_case). */
export const forecastSchema = z.object({
  forecast_time: z.string(),
  horizon: z.number().int(),
  variable: z.string(),
  predicted_value: z.number(),
  model: z.string(),
})

export const modelPredictionsSchema = z.object({
  model: z.string(),
  forecasts: z.array(forecastSchema),
})

export const predictionResponseSchema = z.object({
  city: z.string(),
  country: z.string(),
  generated_at: z.string(),
  last_observation_time: z.string(),
  forecast_horizon: z.number().int(),
  predictions: z.array(modelPredictionsSchema),
})

export type Forecast = z.infer<typeof forecastSchema>
export type ModelPredictions = z.infer<typeof modelPredictionsSchema>
export type PredictionResponse = z.infer<typeof predictionResponseSchema>
