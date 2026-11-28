import { useState } from 'react'
import PatientSelector from './components/PatientSelector.jsx'
import SymptomForm from './components/SymptomForm.jsx'
import SymptomTable from './components/SymptomTable.jsx'

function App() {
  const [patientId, setPatientId] = useState('P-1001')
  // Phase 7: entries live in memory only (lost on page refresh).
  // Phase 8 replaces this with calls to the backend API.
  const [logsByPatient, setLogsByPatient] = useState({})
  const logs = logsByPatient[patientId] ?? []

  async function handleSubmit({ description, severity }) {
    const entry = {
      id: Date.now(),
      patient_id: patientId,
      description,
      severity,
      timestamp: new Date().toISOString(),
    }
    setLogsByPatient((prev) => ({ ...prev, [patientId]: [...(prev[patientId] ?? []), entry] }))
    return true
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
        <PatientSelector patientId={patientId} onChange={setPatientId} />

        <div className="grid-two">
          <SymptomForm onSubmit={handleSubmit} />
        </div>

        <SymptomTable logs={logs} />
      </main>

      <footer className="app-footer">
        HealthTrack is a demo for tracking symptoms only. It does not diagnose conditions or give
        medical advice. Always consult a qualified healthcare provider. All patient data shown is fictional.
      </footer>
    </div>
  )
}

export default App
