import { useState } from 'react'

const MAX_DESCRIPTION = 500
const SEVERITIES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

// onSubmit receives { description, severity } and must return a Promise that
// resolves to true when the entry was saved, or false when it was not.
function SymptomForm({ onSubmit }) {
  const [description, setDescription] = useState('')
  const [severity, setSeverity] = useState(null)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    if (submitting) return // guards against a double click sending twice

    const trimmed = description.trim()
    if (!trimmed) {
      setError('Please describe the symptom.')
      return
    }
    if (!Number.isInteger(severity) || severity < 1 || severity > 10) {
      setError('Please choose a severity from 1 to 10.')
      return
    }

    setError('')
    setSubmitting(true)
    const saved = await onSubmit({ description: trimmed, severity })
    setSubmitting(false)
    // Only clear the form when the save worked, so nothing typed is lost on failure.
    if (saved) {
      setDescription('')
      setSeverity(null)
    }
  }

  return (
    <section className="card" aria-labelledby="form-heading">
      <h2 id="form-heading">Log a symptom</h2>
      <form onSubmit={handleSubmit} noValidate>
        <div className="field">
          <label htmlFor="description">What are you feeling?</label>
          <textarea
            id="description"
            rows={3}
            maxLength={MAX_DESCRIPTION}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g. Throbbing headache behind the eyes"
          />
          <p className="hint">{description.length}/{MAX_DESCRIPTION}</p>
        </div>

        <fieldset className="field severity-picker">
          <legend>Severity <span className="legend-note">(1 = very mild, 10 = worst imaginable)</span></legend>
          <div className="severity-options">
            {SEVERITIES.map((value) => (
              <label key={value} className={`severity-option${severity === value ? ' selected' : ''}`}>
                <input
                  type="radio"
                  name="severity"
                  value={value}
                  checked={severity === value}
                  onChange={() => setSeverity(value)}
                />
                <span>{value}</span>
              </label>
            ))}
          </div>
        </fieldset>

        {error && <p className="form-message error" role="alert">{error}</p>}

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? 'Saving…' : 'Save entry'}
        </button>
      </form>
    </section>
  )
}

export default SymptomForm
