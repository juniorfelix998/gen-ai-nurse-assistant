/**
 * hooks/useGenerate.js
 * Manages streaming state: loading, tokens, plan, error, history.
 */

import { useState, useCallback, useRef } from 'react'
import { streamPlan } from '../api/nutrition'

export function useGenerate() {
  const [status,  setStatus]  = useState('idle')   // idle|loading|streaming|done|error
  const [tokens,  setTokens]  = useState('')
  const [plan,    setPlan]    = useState(null)
  const [error,   setError]   = useState(null)
  const [history, setHistory] = useState([])
  const abortRef  = useRef(null)

  // Use refs to track live state inside the async callback
  // (avoids stale closure bugs)
  const statusRef = useRef('idle')
  const planRef   = useRef(null)

  const setStatusSync = (val) => {
    statusRef.current = val
    setStatus(val)
  }

  const generate = useCallback(async (profile) => {
    if (abortRef.current) abortRef.current.abort()
    const controller = new AbortController()
    abortRef.current = controller

    setStatusSync('loading')
    setTokens('')
    setPlan(null)
    planRef.current = null
    setError(null)

    let firstToken = true

    await streamPlan({
      profile,
      signal: controller.signal,

      onToken: (token) => {
        if (controller.signal.aborted) return
        if (firstToken) { setStatusSync('streaming'); firstToken = false }
        setTokens(prev => prev + token)
      },

      onPlan: (p) => {
        if (controller.signal.aborted) return
        planRef.current = p
        setPlan(p)
        setStatusSync('done')
        setHistory(prev => [...prev, { profile, plan: p }])
      },

      onError: (msg) => {
        if (controller.signal.aborted) return
        // Ensure msg is always a string (never an object/array)
        const safeMsg = typeof msg === 'string'
          ? msg
          : (msg?.message || msg?.error || 'An unexpected error occurred. Please try again.')
        setError(safeMsg)
        setStatusSync('error')
      },
    })

    // Guard: if stream ended without delivering a plan or error
    // (e.g. connection closed silently), move to error state
    if (!controller.signal.aborted) {
      if (statusRef.current === 'streaming' || statusRef.current === 'loading') {
        setError('The model response ended unexpectedly. Please try again.')
        setStatusSync('error')
      }
    }
  }, [])

  const reset = useCallback(() => {
    if (abortRef.current) abortRef.current.abort()
    setStatusSync('idle')
    setTokens('')
    setPlan(null)
    planRef.current = null
    setError(null)
  }, [])

  return { status, tokens, plan, error, history, generate, reset }
}