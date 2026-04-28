/**
 * EvalDashboard.jsx
 * Triggers the /api/evaluate endpoint and renders the results.
 */

import { useState } from 'react'

export function EvalDashboard({ onClose }) {
  const [loading,  setLoading]  = useState(false)
  const [report,   setReport]   = useState(null)
  const [error,    setError]    = useState(null)

  async function runEval() {
    setLoading(true)
    setError(null)
    setReport(null)
    try {
      const res = await fetch('/api/evaluate', { method: 'POST' })
      if (!res.ok) {
        const d = await res.json().catch(() => ({}))
        throw new Error(d?.detail?.message || d?.detail || `HTTP ${res.status}`)
      }
      setReport(await res.json())
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const passColor = (ok) => ok ? '#4caf7d' : '#e57373'

  return (
    <div style={{
      position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.75)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      zIndex: 200, padding: 16,
    }}>
      <div style={{
        background: '#16281e', border: '1px solid #2a4035', borderRadius: 16,
        padding: 28, width: '100%', maxWidth: 600, maxHeight: '90vh',
        overflowY: 'auto',
      }}>
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
          <div>
            <h2 style={{ color: '#e8f0eb', fontSize: 18, fontWeight: 800, margin: 0 }}>
              Evaluation Dashboard
            </h2>
            <p style={{ color: '#4a6b58', fontSize: 12, margin: '4px 0 0' }}>
              Runs all 6 test scenarios against the live model
            </p>
          </div>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#4a6b58', fontSize: 20, cursor: 'pointer' }}>✕</button>
        </div>

        {/* Run button */}
        {!loading && !report && (
          <button
            onClick={runEval}
            style={{
              width: '100%', padding: 13, borderRadius: 10, border: 'none',
              background: '#4caf7d', color: '#0a1a12',
              fontWeight: 700, fontSize: 15, cursor: 'pointer', fontFamily: 'inherit',
            }}
          >
            ▶ Run Full Evaluation (6 Scenarios)
          </button>
        )}

        {/* Warning */}
        {!loading && !report && (
          <p style={{ color: '#4a6b58', fontSize: 11, textAlign: 'center', marginTop: 10 }}>
            ⚠️ This calls Gemma-4-E2B 6 times. Takes 1–3 minutes.
          </p>
        )}

        {/* Loading */}
        {loading && (
          <div style={{ textAlign: 'center', padding: '32px 0' }}>
            <div style={{ fontSize: 32, marginBottom: 12 }}>⚙️</div>
            <p style={{ color: '#4caf7d', fontWeight: 700, fontSize: 14 }}>Running evaluation…</p>
            <p style={{ color: '#4a6b58', fontSize: 12, marginTop: 6 }}>
              Generating plans for all 6 scenarios. Please wait.
            </p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={{ background: '#1a0a0a', border: '1px solid #4a1a1a', borderRadius: 8, padding: '12px 16px', marginTop: 12 }}>
            <p style={{ color: '#e57373', fontSize: 13, margin: 0 }}>⚠️ {error}</p>
            <button onClick={runEval} style={{ marginTop: 10, padding: '8px 16px', background: '#1e3828', border: '1px solid #2d6b4a', borderRadius: 8, color: '#4caf7d', cursor: 'pointer', fontFamily: 'inherit', fontSize: 12 }}>
              Retry
            </button>
          </div>
        )}

        {/* Results */}
        {report && (
          <div>
            {/* Summary banner */}
            <div style={{ background: '#1e3828', border: '1px solid #2d6b4a', borderRadius: 12, padding: '16px 18px', marginBottom: 16 }}>
              <p style={{ color: '#e8f0eb', fontSize: 14, margin: '0 0 12px', fontWeight: 600 }}>{report.summary}</p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: 8 }}>
                {[
                  ['Passed',    `${report.passed}/${report.total_scenarios}`, '#4caf7d'],
                  ['Schema',    `${report.schema_compliance_pct}%`,           '#f0c060'],
                  ['Avg Latency', `${report.avg_latency_s}s`,                 '#5b9bd5'],
                  ['RAG Docs',  `${report.rag_docs}`,                         '#8ba898'],
                ].map(([label, val, color]) => (
                  <div key={label} style={{ background: '#0d1f14', borderRadius: 8, padding: '8px 10px', textAlign: 'center' }}>
                    <div style={{ fontSize: 18, fontWeight: 800, color }}>{val}</div>
                    <div style={{ fontSize: 10, color: '#4a6b58', marginTop: 2 }}>{label}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* Scenario rows */}
            {report.results.map((r) => (
              <div key={r.scenario_id} style={{
                background: '#0d1f14', border: `1px solid ${r.success ? '#2d6b4a' : '#4a1a1a'}`,
                borderRadius: 10, padding: '12px 14px', marginBottom: 8,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: r.issues.length ? 8 : 0 }}>
                  <div>
                    <span style={{ fontSize: 11, fontWeight: 700, color: passColor(r.success) }}>
                      {r.success ? '✅' : '❌'} {r.scenario_id}
                    </span>
                    <span style={{ fontSize: 13, color: '#c8ddd0', marginLeft: 8, fontWeight: 600 }}>
                      {r.scenario_name}
                    </span>
                  </div>
                  <div style={{ textAlign: 'right', fontSize: 11, color: '#4a6b58' }}>
                    <span style={{ color: passColor(r.success) }}>{r.checks_passed}/{r.checks_total} checks</span>
                    {' · '}{r.latency_s}s
                    {r.daily_calories && ` · ${r.daily_calories} kcal`}
                  </div>
                </div>
                {r.issues.length > 0 && (
                  <div style={{ marginTop: 6 }}>
                    {r.issues.map((issue, i) => (
                      <p key={i} style={{ fontSize: 11, color: '#e57373', margin: '2px 0' }}>⚠ {issue}</p>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {/* Re-run button */}
            <button
              onClick={runEval}
              style={{ marginTop: 8, width: '100%', padding: 11, background: 'none', border: '1px solid #2a4035', borderRadius: 10, color: '#4a6b58', cursor: 'pointer', fontSize: 13, fontFamily: 'inherit' }}
            >
              ↻ Re-run Evaluation
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
