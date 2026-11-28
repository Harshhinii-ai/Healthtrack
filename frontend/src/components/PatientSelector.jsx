import { useState } from 'react'

// Fictional demo patients. No real patient data is used anywhere in HealthTrack.
const DEMO_PATIENTS = ['P-1001', 'P-1002', 'P-1003']
const CUSTOM = '__custom__'
// Same rule as the backend (schemas.PATIENT_ID_PATTERN).
const PATIENT_ID_PATTERN = /^[A-Za-z0-9_-]{1,64}$/

function PatientSelector({ patientId, onChange }) {
  const isDemo = DEMO_PATIENTS.includes(patientId)
  const [choice, setChoice] = useState(isDemo ? patientId : CUSTOM)
  const [customId, setCustomId] = useState(isDemo ? '' : patientId)
  const [error, setError] = useState('')

  function handleSelect(event) {
    const value = event.target.value
    setChoice(value)
    setError('')
    if (value !== CUSTOM) onChange(value)
  }

  function handleCustomSubmit(event) {
    event.preventDefault()
    const id = customId.trim()
    if (!PATIENT_ID_PATTERN.test(id)) {
      setError('Use 1–64 letters, numbers, hyphens or underscores.')
      return
    }
    setError('')
    onChange(id)
  }

  return (
    <section className="card patient-selector" aria-label="Patient">
      <div className="field">
        <label htmlFor="patient-select">Patient</label>
        <select id="patient-select" value={choice} onChange={handleSelect}>
          {DEMO_PATIENTS.map((id) => (
            <option key={id} value={id}>{id}</option>
          ))}
          <option value={CUSTOM}>Other patient ID…</option>
        </select>
      </div>

      {choice === CUSTOM && (
        <form className="custom-patient" onSubmit={handleCustomSubmit} noValidate>
          <div className="field">
            <label htmlFor="custom-patient-id">Patient ID</label>
            <input
              id="custom-patient-id"
              value={customId}
              onChange={(e) => setCustomId(e.target.value)}
              placeholder="e.g. P-2001"
              maxLength={64}
              aria-invalid={Boolean(error)}
              aria-describedby={error ? 'custom-patient-error' : undefined}
            />
          </div>
          <button type="submit" className="btn btn-secondary">Load patient</button>
          {error && <p id="custom-patient-error" className="field-error" role="alert">{error}</p>}
        </form>
      )}
    </section>
  )
}

export default PatientSelector
