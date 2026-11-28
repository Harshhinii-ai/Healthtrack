// Timestamps arrive from the API in UTC; we display them in Indian Standard Time,
// the same time zone the trend chart uses to group entries by day.
const timeFormat = new Intl.DateTimeFormat('en-IN', {
  timeZone: 'Asia/Kolkata',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
})

function severityLevel(severity) {
  if (severity <= 3) return 'low'
  if (severity <= 6) return 'medium'
  return 'high'
}

function SymptomTable({ logs, loading, error, onRetry }) {
  return (
    <section className="card" aria-labelledby="history-heading">
      <div className="card-header">
        <h2 id="history-heading">Symptom history</h2>
        {logs.length > 0 && <span className="count">{logs.length} {logs.length === 1 ? 'entry' : 'entries'}</span>}
      </div>

      {error && (
        <div className="form-message error" role="alert">
          <p>Couldn't load the history. {error}</p>
          <button type="button" className="btn btn-secondary retry" onClick={onRetry}>Try again</button>
        </div>
      )}

      {logs.length === 0 ? (
        !error && (
          <p className="empty-state" role="status">
            {loading ? 'Loading history…' : 'No symptoms logged yet. Add the first entry using the form.'}
          </p>
        )
      ) : (
        <div className="table-wrap">
          <table>
            <caption className="visually-hidden">Symptom history, oldest first</caption>
            <thead>
              <tr>
                <th scope="col" className="col-when">Date &amp; time (IST)</th>
                <th scope="col">Symptom</th>
                <th scope="col" className="col-severity">Severity</th>
              </tr>
            </thead>
            <tbody>
              {/* The API returns oldest first, so the newest entry is at the bottom. */}
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="nowrap">
                    <time dateTime={log.timestamp}>{timeFormat.format(new Date(log.timestamp))}</time>
                  </td>
                  <td className="description">{log.description}</td>
                  <td>
                    <span className={`badge badge-${severityLevel(log.severity)}`}>{log.severity}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}

export default SymptomTable
