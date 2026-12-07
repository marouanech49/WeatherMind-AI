export type VariableKey =
  | 'temperature_2m'
  | 'relative_humidity_2m'
  | 'precipitation'
  | 'wind_speed_10m'

export interface VariableMeta {
  key: VariableKey
  label: string
  unit: string
  decimals: number
}

/** Units: wind speed is assumed to be km/h (Open-Meteo default); adjust here if the dataset uses another unit. */
export const VARIABLES: readonly VariableMeta[] = [
  { key: 'temperature_2m', label: 'Temperature', unit: '°C', decimals: 1 },
  { key: 'relative_humidity_2m', label: 'Relative humidity', unit: '%', decimals: 0 },
  { key: 'precipitation', label: 'Precipitation', unit: 'mm', decimals: 2 },
  { key: 'wind_speed_10m', label: 'Wind speed', unit: 'km/h', decimals: 1 },
]

export const PRESSURE_UNIT = 'hPa'
