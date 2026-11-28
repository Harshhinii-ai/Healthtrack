import { useEffect, useState } from 'react'
import PatientSelector from './components/PatientSelector.jsx'
import SymptomForm from './components/SymptomForm.jsx'
import SymptomTable from './components/SymptomTable.jsx'
import { createSymptom, getSymptoms } from './services/api.js'

function App() {
  const [patientId, setPatientId] = useState('P-1001')
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  // Bumping this number tells the effect below to fetch the history again.
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    // If the patient changes before this request finishes, `ignore` stops the
    // old (now wrong) response from overwriting the new patient's data.
    let ignore = false
    getSymptoms(patientId)
      .then((data) => { if (!ignore) setLogs(data) })
      .catch((error) => { if (!ignore) setLoadError(error.message) })
      .finally(() => { if (!ignore) setLoading(false) })

    return () => { ignore = true }
  }, [patientId, refreshKey])

  // Loading flags are set here, in the events that trigger a fetch, rather than
  // inside the effect (React's recommendation: avoids an extra render).
  function reloadHistory() {
    setLoading(true)
    setLoadError('')
    setRefreshKey((key) => key + 1)
  }

  function handlePatientChange(id) {
    if (id === patientId) return
    setLogs([]) // never show one patient's entries under another patient's ID
    setLoading(true)
    setLoadError('')
    setPatientId(id)
  }

  async function handleSubmit({ description, severity }) {
    // Throws an ApiError on failure; SymptomForm catches it and shows the message.
    await createSymptom({ patientId, description, severity })
    reloadHistory() // so the table shows the saved entry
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

        <div className="grid-two">
          <SymptomForm key={patientId} onSubmit={handleSubmit} />
        </div>

        <SymptomTable
          logs={logs}
          loading={loading}
          error={loadError}
          onRetry={reloadHistory}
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
