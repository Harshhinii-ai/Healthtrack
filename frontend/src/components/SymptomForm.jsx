import { useRef, useState } from 'react'

const MAX_DESCRIPTION = 500
const SEVERITIES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

// onSubmit receives { description, severity } and returns a Promise that
// throws (with a readable message) if the entry could not be saved.
function SymptomForm({ onSubmit }) {
  const [description, setDescription] = useState('')
  const [severity, setSeverity] = useState(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)
  // A ref changes instantly, unlike state, which only updates on the next render.
  // Two very fast clicks can both run before React re-renders and disables the
  // button, so the ref is what actually blocks the second submit.
  const inFlight = useRef(false)

  async function handleSubmit(event) {
    event.preventDefault()
    if (inFlight.current) return
    setSuccess('')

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
    inFlight.current = true
    setSubmitting(true)
    try {
      await onSubmit({ description: trimmed, severity })
      // Only clear the form after a successful save. On failure (catch below)
      // everything the patient typed stays in place so they can retry.
      setDescription('')
      setSeverity(null)
      setSuccess('Symptom saved.')
    } catch (submitError) {
      setError(`Not saved: ${submitError.message}`)
    } finally {
      inFlight.current = false
      setSubmitting(false)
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
            onChange={(e) => {
              setDescription(e.target.value)
              setSuccess('')
            }}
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
        {success && <p className="form-message success" role="status">{success}</p>}

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? 'Saving…' : 'Save entry'}
        </button>
      </form>
    </section>
  )
}

export default SymptomForm
