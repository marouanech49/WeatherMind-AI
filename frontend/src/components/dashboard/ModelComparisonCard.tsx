import type { PredictionResponse } from '../../types/prediction'
import { summarize } from '../../utils/forecast'
import { formatNumber } from '../../utils/format'
import { modelColor } from '../../utils/models'
import { VARIABLES } from '../../utils/variables'

export default function ModelComparisonCard({ response, models }: { response: PredictionResponse; models: string[] }) {
  return (
    <section aria-labelledby="forecast-summary-title" className="rounded-2xl border border-line bg-white p-5 shadow-sm">
      <h2 id="forecast-summary-title" className="text-sm font-semibold">24-hour forecast summary</h2>
      <p className="text-xs text-ink-soft">Mean over the forecast window, with the minimum and maximum below it.</p>
      <div className="mt-4 overflow-x-auto">
        <table className="w-full min-w-[34rem] text-left text-sm">
          <thead>
            <tr className="border-b border-line text-xs text-ink-soft">
              <th scope="col" className="py-2 pr-4 font-medium">Variable</th>
              {models.map((model) => (
                <th key={model} scope="col" className="py-2 pr-4 font-medium">
                  <span className="mr-2 inline-block h-2 w-2 rounded-full" style={{ backgroundColor: modelColor(model) }} aria-hidden="true" />
                  {model}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {VARIABLES.map((variable) => (
              <tr key={variable.key} className="border-b border-line last:border-0">
                <th scope="row" className="py-3 pr-4 font-medium">{variable.label}</th>
                {models.map((model) => {
                  const summary = summarize(response, model, variable.key)
                  return (
                    <td key={model} className="py-3 pr-4 align-top">
                      {summary ? (
                        <>
                          <span className="font-semibold">{formatNumber(summary.mean, variable.decimals)}</span>
                          <span className="ml-1 text-xs text-ink-soft">{variable.unit}</span>
                          <span className="block text-xs text-ink-soft">
                            {formatNumber(summary.min, variable.decimals)} to {formatNumber(summary.max, variable.decimals)}
                          </span>
                        </>
                      ) : (
                        <span className="text-ink-soft">—</span>
                      )}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
