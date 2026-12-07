/** Empty string = same origin (Vite proxy in dev). Set VITE_API_BASE_URL to call the backend directly. */
export const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? ''

export const APP_NAME = 'WeatherMind AI'
export const CITY_LABEL = 'Fes, Morocco'
