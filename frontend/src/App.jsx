import { useEffect, useState } from 'react'
import PatientSelector from './components/PatientSelector.jsx'
import SeverityChart from './components/SeverityChart.jsx'
import SummaryCards from './components/SummaryCards.jsx'
import SymptomForm from './components/SymptomForm.jsx'
import SymptomTable from './components/SymptomTable.jsx'
import { createSymptom, getSymptoms, getTrend } from './services/api.js'

const TREND_DAYS = 30

function App() {
  const [patientId, setPatientId] = useState('P-1001')
  const [logs, setLogs] = useState([])
  const [trend, setTrend] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  const [trendError, setTrendError] = useState('')
  // Bumping this number tells the effect below to fetch the data again.
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    // If the patient changes before these requests finish, `ignore` stops the
    // old (now wrong) responses from overwriting the new patient's data.
    let ignore = false
    // allSettled: wait for both requests; one failing doesn't hide the other's result.
    Promise.allSettled([getSymptoms(patientId), getTrend(patientId, TREND_DAYS)]).then(
      ([history, trendResult]) => {
        if (ignore) return
        if (history.status === 'fulfilled') setLogs(history.value)
        else setLoadError(history.reason.message)
        if (trendResult.status === 'fulfilled') setTrend(trendResult.value)
        else setTrendError(trendResult.reason.message)
        setLoading(false)
      },
    )
    return () => { ignore = true }
  }, [patientId, refreshKey])

  // Loading flags are set here, in the events that trigger a fetch, rather than
  // inside the effect (React's recommendation: avoids an extra render).
  function resetLoadState() {
    setLoading(true)
    setLoadError('')
    setTrendError('')
  }

  function reloadData() {
    resetLoadState()
    setRefreshKey((key) => key + 1)
  }

  function handlePatientChange(id) {
    if (id === patientId) return
    // Never show one patient's data under another patient's ID.
    setLogs([])
    setTrend([])
    resetLoadState()
    setPatientId(id)
  }

  async function handleSubmit({ description, severity }) {
    // Throws an ApiError on failure; SymptomForm catches it and shows the message.
    await createSymptom({ patientId, description, severity })
    reloadData() // so the table, cards and chart include the saved entry
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">+</span>
          <div>
            <h1>HealthTrack</h1>
            <p className="tagline">Log your symptoms and share the trend with your doctor.</p>
          </div>
        </div>
      </header>

      <main className="app-main">
        <PatientSelector patientId={patientId} onChange={handlePatientChange} />

        <SummaryCards logs={logs} />

        <div className="grid-two">
          <SymptomForm key={patientId} onSubmit={handleSubmit} />
          <SeverityChart
            points={trend}
            days={TREND_DAYS}
            loading={loading}
            error={trendError}
            onRetry={reloadData}
          />
        </div>

        <SymptomTable
          logs={logs}
          loading={loading}
          error={loadError}
          onRetry={reloadData}
        />
      </main>

      <footer className="app-footer">
        HealthTrack is a demo for tracking symptoms only. It does not diagnose conditions or give
        medical advice. Always consult a qualified healthcare provider. All patient data shown is fictional.
      </footer>
    </div>
  )
}

export default App
