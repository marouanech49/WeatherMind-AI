import { apiClient } from './axiosClient'
import { parseResponse } from './validate'
import { usersSchema } from '../types/user'
import type { RegistrationForm, User } from '../types/user'

export async function getUsers(signal?: AbortSignal): Promise<User[]> {
  const { data } = await apiClient.get<unknown>('/api/users', { signal })
  return parseResponse(usersSchema, data, 'users')
}

/** The response body is ignored: it is never displayed or stored. */
export async function registerUser(payload: RegistrationForm): Promise<void> {
  await apiClient.post('/api/users', payload)
}
