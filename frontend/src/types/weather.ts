import { z } from 'zod'

const measurement = z.number().nullable()

/** Response of GET /api/weather/current (Java backend, camelCase). */
export const currentWeatherSchema = z.object({
  city: z.string(),
  country: z.string(),
  observationTime: z.string(),
  temperature: measurement,
  humidity: measurement,
  precipitation: measurement,
  windSpeed: measurement,
  surfacePressure: measurement.optional(),
})

export type CurrentWeather = z.infer<typeof currentWeatherSchema>
