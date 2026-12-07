import { apiClient } from './axiosClient'
import { parseResponse } from './validate'
import { currentWeatherSchema } from '../types/weather'
import type { CurrentWeather } from '../types/weather'

export async function getCurrentWeather(signal?: AbortSignal): Promise<CurrentWeather> {
  const { data } = await apiClient.get<unknown>('/api/weather/current', { signal })
  return parseResponse(currentWeatherSchema, data, 'current weather')
}
