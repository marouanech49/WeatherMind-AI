/** Models the backend is expected to serve, in display order. */
export const EXPECTED_MODELS = ['Random Forest', 'XGBoost', 'LSTM'] as const

const MODEL_COLORS: Record<string, string> = {
  'Random Forest': '#2563eb',
  XGBoost: '#06b6d4',
  LSTM: '#f59e0b',
}

export function modelColor(model: string): string {
  return MODEL_COLORS[model] ?? '#64748b'
}
