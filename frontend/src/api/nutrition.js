/**
 * api/nutrition.js
 * All communication with the FastAPI backend.
 */

const BASE = ''  // Vite proxy handles /api → localhost:8000

/** Check backend + Ollama health */
export async function fetchHealth() {
  const res = await fetch(`${BASE}/health`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

/**
 * Safely extract a readable error string from any response body.
 * Handles FastAPI's array-of-objects validation errors,
 * our custom {detail: {message}} errors, and plain strings.
 */
function extractErrorMsg(data, status) {
  if (!data) return `Server error (HTTP ${status})`

  const detail = data.detail

  // FastAPI request validation error → array of {loc, msg, type}
  if (Array.isArray(detail)) {
    const first = detail[0]
    if (first?.msg) {
      const field = first.loc ? first.loc.slice(-1)[0] : 'field'
      return `Validation error on "${field}": ${first.msg}`
    }
    return `Validation error (HTTP ${status})`
  }

  // Our custom error objects {error, message}
  if (typeof detail === 'object' && detail !== null) {
    return detail.message || detail.error || JSON.stringify(detail)
  }

  // Plain string
  if (typeof detail === 'string') return detail

  return `HTTP ${status} error`
}

/**
 * Stream a nutrition plan via SSE.
 * @param {object}   profile  - UserProfile fields
 * @param {function} onToken  - called with each string token
 * @param {function} onPlan   - called once with the final plan object
 * @param {function} onError  - called with a readable error string
 * @param {AbortSignal} signal
 */
export async function streamPlan({ profile, onToken, onPlan, onError, signal }) {
  let res
  try {
    res = await fetch(`${BASE}/api/generate/stream`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ profile }),
      signal,
    })
  } catch (err) {
    if (err.name === 'AbortError') return
    onError('Cannot reach the backend. Is FastAPI running on port 8000?')
    return
  }

  // Non-200 response (e.g. FastAPI 422 validation, 503 Ollama offline)
  if (!res.ok) {
    let data = {}
    try { data = await res.json() } catch {}
    onError(extractErrorMsg(data, res.status))
    return
  }

  const reader  = res.body.getReader()
  const decoder = new TextDecoder()
  let   buffer  = ''

  while (true) {
    let chunk
    try {
      chunk = await reader.read()
    } catch (err) {
      if (err.name !== 'AbortError') onError('Connection lost during streaming.')
      return
    }
    const { done, value } = chunk
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()  // keep incomplete last line

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const raw = line.slice(6).trim()
      if (!raw) continue
      try {
        const event = JSON.parse(raw)
        if (event.type === 'token') onToken(event.content)
        if (event.type === 'plan')  onPlan(event.content)
        if (event.type === 'error') onError(
          typeof event.content === 'string'
            ? event.content
            : 'The model failed to generate a valid plan. Please try again.'
        )
      } catch { /* malformed SSE line, skip */ }
    }
  }
}