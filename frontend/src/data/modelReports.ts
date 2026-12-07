/**
 * STATIC REPORT DATA ADAPTER.
 * Values are copied verbatim from the evaluation reports in ml-model/reports/ (read on 2026-12-05):
 *   - model_comparison.csv  -> MODEL_REPORT (validation and test metrics)
 *   - best_models.csv       -> BEST_MODELS
 * The backend exposes no metrics endpoint. If the reports are regenerated, update this file.
 * Nothing here is computed or estimated by the frontend.
 */
import type { VariableKey } from '../utils/variables'

export type ReportDataset = 'Test' | 'Validation'
export type ReportModel = 'Random Forest' | 'XGBoost' | 'LSTM'

export interface ReportRow {
  dataset: ReportDataset
  variable: VariableKey
  model: ReportModel
  mae: number
  rmse: number
  r2: number
}

export interface BestModelRow {
  variable: VariableKey
  model: ReportModel
  mae: number
  rmse: number
  r2: number
}

export const REPORT_SOURCES = {
  comparison: 'ml-model/reports/model_comparison.csv',
  best: 'ml-model/reports/best_models.csv',
  readOn: '5 Dec 2026',
} as const

export const MODEL_REPORT: readonly ReportRow[] = [
  { dataset: 'Test', variable: 'temperature_2m', model: 'Random Forest', mae: 1.4014442043013713, rmse: 1.8836680260502672, r2: 0.9478816081769487 },
  { dataset: 'Test', variable: 'temperature_2m', model: 'XGBoost', mae: 1.3169435262680054, rmse: 1.791575370355086, r2: 0.952852189540863 },
  { dataset: 'Test', variable: 'temperature_2m', model: 'LSTM', mae: 1.4389491081237793, rmse: 1.8976664291994576, r2: 0.9471044540405273 },
  { dataset: 'Test', variable: 'relative_humidity_2m', model: 'Random Forest', mae: 7.093414382218394, rmse: 9.581990087900524, r2: 0.8340185083353333 },
  { dataset: 'Test', variable: 'relative_humidity_2m', model: 'XGBoost', mae: 7.107519626617432, rmse: 9.607214807371617, r2: 0.8331436514854431 },
  { dataset: 'Test', variable: 'relative_humidity_2m', model: 'LSTM', mae: 7.126998424530029, rmse: 9.509647088948551, r2: 0.8365154266357422 },
  { dataset: 'Test', variable: 'precipitation', model: 'Random Forest', mae: 0.10327850838181933, rmse: 0.353154384383343, r2: 0.05058923705335363 },
  { dataset: 'Test', variable: 'precipitation', model: 'XGBoost', mae: 0.1165350005030632, rmse: 0.3638180898732708, r2: -0.007612404879182577 },
  { dataset: 'Test', variable: 'precipitation', model: 'LSTM', mae: 0.10111204534769058, rmse: 0.36291339667314626, r2: -0.002709820866584778 },
  { dataset: 'Test', variable: 'wind_speed_10m', model: 'Random Forest', mae: 3.1539213964378923, rmse: 4.378699690390739, r2: 0.4385536555627841 },
  { dataset: 'Test', variable: 'wind_speed_10m', model: 'XGBoost', mae: 3.1285011768341064, rmse: 4.349991958435343, r2: 0.44588327407836914 },
  { dataset: 'Test', variable: 'wind_speed_10m', model: 'LSTM', mae: 3.0011532306671143, rmse: 4.248278998686832, r2: 0.47149625420570374 },
  { dataset: 'Validation', variable: 'temperature_2m', model: 'Random Forest', mae: 1.4390350039274036, rmse: 1.9597491986177458, r2: 0.9494441062690151 },
  { dataset: 'Validation', variable: 'temperature_2m', model: 'XGBoost', mae: 1.3788083791732788, rmse: 1.8766210542130564, r2: 0.9536425471305847 },
  { dataset: 'Validation', variable: 'temperature_2m', model: 'LSTM', mae: 1.5514354705810547, rmse: 2.017781013856348, r2: 0.9464043974876404 },
  { dataset: 'Validation', variable: 'relative_humidity_2m', model: 'Random Forest', mae: 7.6384171291283565, rmse: 10.276644350791704, r2: 0.8253597000944994 },
  { dataset: 'Validation', variable: 'relative_humidity_2m', model: 'XGBoost', mae: 7.521509647369385, rmse: 10.241371430708794, r2: 0.8265512585639954 },
  { dataset: 'Validation', variable: 'relative_humidity_2m', model: 'LSTM', mae: 7.564567565917969, rmse: 10.181580865868652, r2: 0.8285735249519348 },
  { dataset: 'Validation', variable: 'precipitation', model: 'Random Forest', mae: 0.10699517218010135, rmse: 0.3849568066165786, r2: 0.08433471520218906 },
  { dataset: 'Validation', variable: 'precipitation', model: 'XGBoost', mae: 0.12416064739227295, rmse: 0.39658343200511365, r2: 0.02818584442138672 },
  { dataset: 'Validation', variable: 'precipitation', model: 'LSTM', mae: 0.11193599551916122, rmse: 0.40343311201053944, r2: -0.005624646786600351 },
  { dataset: 'Validation', variable: 'wind_speed_10m', model: 'Random Forest', mae: 2.9954573691776516, rmse: 3.981562159812047, r2: 0.44018288915700615 },
  { dataset: 'Validation', variable: 'wind_speed_10m', model: 'XGBoost', mae: 2.9743874073028564, rmse: 3.960941352315681, r2: 0.44596633315086365 },
  { dataset: 'Validation', variable: 'wind_speed_10m', model: 'LSTM', mae: 2.847761869430542, rmse: 3.9047422627321637, r2: 0.4615773856639862 },
]

export const BEST_MODELS: readonly BestModelRow[] = [
  { variable: 'temperature_2m', model: 'XGBoost', mae: 1.3169435262680054, rmse: 1.791575370355086, r2: 0.952852189540863 },
  { variable: 'relative_humidity_2m', model: 'Random Forest', mae: 7.093414382218394, rmse: 9.581990087900524, r2: 0.8340185083353333 },
  { variable: 'precipitation', model: 'LSTM', mae: 0.10111204534769058, rmse: 0.36291339667314626, r2: -0.002709820866584778 },
  { variable: 'wind_speed_10m', model: 'LSTM', mae: 3.0011532306671143, rmse: 4.248278998686832, r2: 0.47149625420570374 },
]
