// All three figures are worked out from the full history the page already has,
// so no extra API call is needed.
function SummaryCards({ logs }) {
  const total = logs.length
  const average = total
    ? (logs.reduce((sum, log) => sum + log.severity, 0) / total).toFixed(1)
    : '–'
  // History is sorted oldest → newest, so the latest entry is the last one.
  const latest = total ? logs[total - 1].severity : '–'

  return (
    <section className="summary-cards" aria-label="Summary">
      <div className="card summary-card">
        <p className="summary-label">Total logs <span className="summary-scope">(all time)</span></p>
        <p className="summary-value">{total}</p>
      </div>
      <div className="card summary-card">
        <p className="summary-label">Average severity <span className="summary-scope">(all time)</span></p>
        <p className="summary-value">{average}{total > 0 && <span className="summary-unit"> / 10</span>}</p>
      </div>
      <div className="card summary-card">
        <p className="summary-label">Latest severity</p>
        <p className="summary-value">{latest}{total > 0 && <span className="summary-unit"> / 10</span>}</p>
      </div>
    </section>
  )
}

export default SummaryCards
