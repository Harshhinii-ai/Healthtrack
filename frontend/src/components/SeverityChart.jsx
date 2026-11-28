import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

const DAY_MS = 24 * 60 * 60 * 1000
// Recharts needs real colour values, not CSS variables. Keep in sync with App.css.
const COLORS = { grid: '#dde3e6', axisText: '#4a5a63', line: '#0f766e' } // --border, --text-muted, --teal
const SEVERITY_TICKS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

// The API's dates are IST calendar dates like "2026-11-21". We place each at
// midnight UTC purely as a position on the axis, and format it back in UTC so
// the label shows the same date the API sent, whatever the viewer's time zone.
const toAxisValue = (isoDate) => Date.parse(`${isoDate}T00:00:00Z`)
const dayLabel = new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const todayInIst = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Kolkata' }).format(new Date())

function ChartTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const point = payload[0].payload
  return (
    <div className="chart-tooltip">
      <strong>{dayLabel.format(point.x)}</strong>
      <div>Average severity: {point.average_severity}</div>
      <div>{point.count} {point.count === 1 ? 'entry' : 'entries'}</div>
    </div>
  )
}

function SeverityChart({ points, days, loading, error, onRetry }) {
  const data = points.map((p) => ({ ...p, x: toAxisValue(p.date) }))
  // A fixed 30-day x-axis, so gaps between logged days are shown as real gaps in time.
  const end = toAxisValue(todayInIst())
  const start = end - (days - 1) * DAY_MS
  // Weekly labels counted back from today, so the whole window is labelled.
  const xTicks = []
  for (let t = end; t >= start; t -= 7 * DAY_MS) xTicks.unshift(t)

  let body
  if (error) {
    body = (
      <div className="form-message error" role="alert">
        <p>Couldn't load the trend. {error}</p>
        <button type="button" className="btn btn-secondary retry" onClick={onRetry}>Try again</button>
      </div>
    )
  } else if (data.length === 0) {
    body = (
      <p className="empty-state" role="status">
        {loading ? 'Loading trend…' : `No entries in the last ${days} days yet. Log a symptom to start the trend.`}
      </p>
    )
  } else {
    body = (
      <>
        <div className="chart-box">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: -16 }}>
              <CartesianGrid stroke={COLORS.grid} strokeDasharray="3 3" />
              <XAxis
                dataKey="x"
                type="number"
                scale="time"
                domain={[start, end]}
                tickFormatter={(value) => dayLabel.format(value)}
                ticks={xTicks}
                tick={{ fill: COLORS.axisText, fontSize: 12 }}
              />
              <YAxis
                domain={[1, 10]}
                ticks={SEVERITY_TICKS}
                allowDecimals={false}
                tick={{ fill: COLORS.axisText, fontSize: 12 }}
              />
              <Tooltip content={<ChartTooltip />} />
              <Line
                type="linear"
                dataKey="average_severity"
                stroke={COLORS.line}
                strokeWidth={2.5}
                dot={{ r: 4, fill: COLORS.line }}
                activeDot={{ r: 6 }}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
        {data.length === 1 && (
          <p className="chart-note">Only one day logged so far. Log on more days to see a trend line.</p>
        )}
      </>
    )
  }

  return (
    <section className="card" aria-labelledby="chart-heading">
      <h2 id="chart-heading">Average severity · last {days} days</h2>
      {body}
      <p className="chart-note">
        Daily average of logged severity (days in IST). For discussion with your doctor; not a diagnosis.
      </p>
    </section>
  )
}

export default SeverityChart
