// The ONLY file that calls fetch(). Components call these functions instead, so
// every network detail and error message lives in one place.

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TIMEOUT_MS = 10000

class ApiError extends Error {}

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      // Only requests with a body need this header. Sending it on GET would make
      // the browser ask the API for CORS permission (an extra OPTIONS request)
      // before every single load.
      headers: options.body ? { 'Content-Type': 'application/json' } : undefined,
      // Give up if the server doesn't answer in time, instead of waiting forever.
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch (error) {
    // fetch only throws when no response arrived at all: server down, no
    // internet, blocked by CORS, or our timeout fired.
    if (error.name === 'TimeoutError') {
      throw new ApiError('The server took too long to respond. Please try again.')
    }
    throw new ApiError("Can't reach the server. Check your connection and try again.")
  }

  // A response arrived, but it might be an error page rather than JSON.
  const body = await response.json().catch(() => null)

  if (response.status >= 500) {
    throw new ApiError('The server ran into a problem. Please try again in a moment.')
  }
  if (!response.ok) {
    throw new ApiError(body?.error ?? `Request failed (status ${response.status}).`)
  }
  return body
}

export function getSymptoms(patientId) {
  return request(`/api/patients/${encodeURIComponent(patientId)}/symptoms`)
}

export function getTrend(patientId, days) {
  return request(`/api/patients/${encodeURIComponent(patientId)}/trend?days=${days}`)
}

export function createSymptom({ patientId, description, severity }) {
  return request('/api/symptoms', {
    method: 'POST',
    body: JSON.stringify({ patient_id: patientId, description, severity }),
  })
}
