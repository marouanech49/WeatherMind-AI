import { apiClient } from './axiosClient'
import { parseResponse } from './validate'
import { predictionResponseSchema } from '../types/prediction'
import type { PredictionResponse } from '../types/prediction'
import { storedPredictionsSchema } from '../types/history'
import type { StoredPrediction } from '../types/history'

/** The ML pipeline can take a few seconds to answer, so it gets a longer timeout. */
const PREDICTION_TIMEOUT_MS = 60_000

export async function getPythonPredictions(signal?: AbortSignal): Promise<PredictionResponse> {
  const { data } = await apiClient.get<unknown>('/api/python/predictions', {
    signal,
    timeout: PREDICTION_TIMEOUT_MS,
  })
  return parseResponse(predictionResponseSchema, data, 'predictions')
}

/**
 * The shape of /api/python/health has not been verified, so only its reachability is used:
 * resolves when the endpoint answers with a 2xx status, rejects with an ApiError otherwise.
 */
export async function checkPythonHealth(signal?: AbortSignal): Promise<true> {
  await apiClient.get<unknown>('/api/python/health', { signal })
  return true
}

export async function getStoredPredictions(signal?: AbortSignal): Promise<StoredPrediction[]> {
  const { data } = await apiClient.get<unknown>('/api/predictions', { signal, timeout: PREDICTION_TIMEOUT_MS })
  return parseResponse(storedPredictionsSchema, data, 'stored predictions')
}

/** Asks the backend to synchronise predictions into MySQL. The response body is not used. */
export async function syncPredictions(): Promise<void> {
  await apiClient.post('/api/predictions/sync', undefined, { timeout: PREDICTION_TIMEOUT_MS })
}
