/**
 * App.jsx — Phase 3/4 main application
 * Full chat UI: profile form → streaming → plan display
 */

import { useEffect, useState, useRef } from 'react'
import { useGenerate }        from './hooks/useGenerate'
import { fetchHealth }        from './api/nutrition'
import { ProfileForm }        from './components/ProfileForm'
import { StreamingIndicator } from './components/StreamingIndicator'
import { PlanView }           from './components/PlanView'
import { HistorySidebar }     from './components/HistorySidebar'
import { EvalDashboard }      from './components/EvalDashboard'

export default function App() {
  const { status, tokens, plan, error, history, generate, reset } = useGenerate()
  const [health,      setHealth]      = useState(null)
  const [shownPlan,   setShownPlan]   = useState(null)
  const [lastProfile, setLastProfile] = useState(null)
  const [showEval,    setShowEval]    = useState(false)
  const [retryMsg,    setRetryMsg]    = useState(null)
  const planRef = useRef(null)

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: 'error', ollama_reachable: false }))
  }, [])

  useEffect(() => {
    if (plan) {
      setShownPlan(plan)
      setRetryMsg(null)
      setTimeout(() => planRef.current?.scrollIntoView({
        behavior: 'smooth', block: 'start'
      }), 100)
    }
  }, [plan])

  // Listen for retrying events by watching tokens for the retrying marker
  useEffect(() => {
    if (status === 'error') setRetryMsg(null)
  }, [status])

  function handleSubmit(profile) {
    setLastProfile(profile)
    setShownPlan(null)
    setRetryMsg(null)
    generate(profile)
  }

  function handleReset() {
    reset()
    setShownPlan(null)
    setLastProfile(null)
    setRetryMsg(null)
  }

  const ollamaOk  = health?.ollama_reachable
  const isWorking = status === 'loading' || status === 'streaming'
  const hasError  = status === 'error' && error
  const showForm  = !isWorking && !shownPlan   // show form when idle OR after error
  const showPlan  = !!shownPlan && !isWorking

  // Extract RAG doc count from health message
  const ragCount = health?.message?.match(/RAG: (\d+)/)?.[1] ?? '?'

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500;600&display=swap');
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        body { background: #0d1f14; font-family: 'DM Sans', system-ui, sans-serif; }
        @keyframes fadeUp { from{opacity:0;transform:translateY(14px)} to{opacity:1;transform:translateY(0)} }
        @keyframes pulse  { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:.4;transform:scale(.85)} }
        @keyframes blink  { 0%,100%{opacity:1} 50%{opacity:0} }
        @keyframes spin   { to{transform:rotate(360deg)} }
        @keyframes shake  { 0%,100%{transform:translateX(0)} 20%,60%{transform:translateX(-4px)} 40%,80%{transform:translateX(4px)} }
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-track { background: #0d1f14; }
        ::-webkit-scrollbar-thumb { background: #2a4035; border-radius: 4px; }
        input, select, textarea, button { font-family: inherit; }
        input:focus, select:focus, textarea:focus { border-color: #4caf7d !important; }
      `}</style>

      <div style={{ minHeight: '100vh', background: '#0d1f14', padding: '0 16px 64px' }}>
        <div style={{ maxWidth: 560, margin: '0 auto' }}>

          {/* ── Header ── */}
          <div style={{ textAlign: 'center', padding: '32px 0 24px', animation: 'fadeUp 0.5s ease' }}>
            <div style={{
              display: 'inline-flex', alignItems: 'center', gap: 7,
              background: '#1e3828', border: '1px solid #2d6b4a',
              borderRadius: 20, padding: '4px 14px', marginBottom: 16,
              fontSize: 11, color: '#4caf7d', fontWeight: 700, letterSpacing: '0.08em',
            }}>
              <span style={{ width:6, height:6, borderRadius:'50%', background:'#4caf7d', animation:'pulse 2s infinite' }} />
              GEMMA-4-E2B · LOCAL · {ragCount} KB DOCS
            </div>
            <h1 style={{
              fontFamily: 'Syne, sans-serif', fontSize: 32, fontWeight: 800,
              color: '#e8f0eb', lineHeight: 1.1, marginBottom: 8,
            }}>
              AI Nutrition &<br />
              <span style={{ color: '#4caf7d' }}>Fitness Assistant</span>
            </h1>
            <p style={{ color: '#4a6b58', fontSize: 13, lineHeight: 1.6 }}>
              Personalised meal plans and workouts — generated locally.
            </p>
            <button
              onClick={() => setShowEval(true)}
              style={{
                marginTop: 12, padding: '6px 16px', borderRadius: 20,
                background: 'none', border: '1px solid #2a4035',
                color: '#4a6b58', fontSize: 11, cursor: 'pointer',
              }}
            >
              📊 Evaluation Dashboard
            </button>
          </div>

          {/* ── Ollama offline banner ── */}
          {health && !ollamaOk && (
            <div style={{
              background: '#1a1200', border: '1px solid #4a3800',
              borderRadius: 10, padding: '12px 16px', marginBottom: 16,
              animation: 'fadeUp 0.4s ease',
            }}>
              <p style={{ color: '#f0c060', fontSize: 13, fontWeight: 600, marginBottom: 4 }}>
                ⚠️ Ollama not detected
              </p>
              <p style={{ color: '#8b7840', fontSize: 12, lineHeight: 1.7 }}>
                Run in a terminal:<br />
                <code style={{ color: '#f0c060' }}>OLLAMA_ORIGINS="*" ollama serve</code>
              </p>
            </div>
          )}

          {/* ── Error banner — always shows readable string ── */}
          {hasError && (
            <div style={{
              background: '#1a0a0a', border: '1px solid #4a1a1a',
              borderRadius: 10, padding: '14px 16px', marginBottom: 16,
              animation: 'shake 0.4s ease, fadeUp 0.3s ease',
            }}>
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: 10 }}>
                <span style={{ fontSize: 18, flexShrink: 0 }}>⚠️</span>
                <div style={{ flex: 1 }}>
                  <p style={{ color: '#e57373', fontSize: 13, fontWeight: 600, marginBottom: 4 }}>
                    Generation failed
                  </p>
                  <p style={{ color: '#9a5050', fontSize: 12, lineHeight: 1.6 }}>
                    {/* error is always a string thanks to useGenerate fixes */}
                    {String(error)}
                  </p>
                  <p style={{ color: '#6b4040', fontSize: 11, marginTop: 6 }}>
                    Try adjusting your profile details or simplifying dietary restrictions,
                    then click Generate again.
                  </p>
                </div>
              </div>
              <button
                onClick={handleReset}
                style={{
                  marginTop: 10, padding: '7px 16px',
                  background: '#1e3828', border: '1px solid #2d6b4a',
                  borderRadius: 8, color: '#4caf7d',
                  cursor: 'pointer', fontSize: 12, fontFamily: 'inherit',
                }}
              >
                ← Try Again
              </button>
            </div>
          )}

          {/* ── Main card ── */}
          <div style={{
            background: '#16281e', border: '1px solid #2a4035', borderRadius: 16,
            padding: 24, boxShadow: '0 4px 24px rgba(0,0,0,0.4)',
            animation: 'fadeUp 0.5s ease 0.1s both',
          }}>

            {/* Profile form — shown when idle, after error, or after plan reset */}
            {showForm && (
              <ProfileForm onSubmit={handleSubmit} loading={isWorking} />
            )}

            {/* Streaming indicator */}
            {isWorking && (
              <StreamingIndicator tokens={tokens} status={status} />
            )}

            {/* Plan display */}
            {showPlan && (
              <div ref={planRef}>
                <PlanView plan={shownPlan} profile={lastProfile} onReset={handleReset} />
              </div>
            )}
          </div>

          {/* ── Footer pills ── */}
          <div style={{ display:'flex', justifyContent:'center', gap:14, marginTop:14, flexWrap:'wrap' }}>
            {[['🔒','Privacy-first'],['⚡',`${ragCount} KB docs`],['🌿','Apache 2.0'],['🤖','Gemma-4-E2B']].map(([icon,label]) => (
              <span key={label} style={{ fontSize:11, color:'#1e3828', display:'flex', alignItems:'center', gap:3 }}>
                {icon} {label}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* ── History sidebar ── */}
      <HistorySidebar
        history={history}
        onSelect={(p) => { setShownPlan(p); reset() }}
      />

      {/* ── Evaluation modal ── */}
      {showEval && <EvalDashboard onClose={() => setShowEval(false)} />}
    </>
  )
}