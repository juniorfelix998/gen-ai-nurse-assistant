/**
 * HistorySidebar.jsx
 * Collapsible sidebar showing previous plan sessions.
 */

import { useState } from 'react'

export function HistorySidebar({ history, onSelect }) {
  const [open, setOpen] = useState(false)

  if (history.length === 0) return null

  return (
    <>
      {/* Toggle button */}
      <button
        onClick={() => setOpen(o => !o)}
        style={{
          position: 'fixed', bottom: 20, right: 20,
          background: '#1e3828', border: '1px solid #2d6b4a',
          borderRadius: 20, padding: '8px 16px',
          color: '#4caf7d', fontSize: 12, fontWeight: 700,
          cursor: 'pointer', fontFamily: 'inherit',
          boxShadow: '0 4px 16px rgba(0,0,0,0.4)',
          zIndex: 100,
        }}
      >
        📋 History ({history.length})
      </button>

      {/* Sidebar panel */}
      {open && (
        <div style={{
          position: 'fixed', right: 20, bottom: 64,
          width: 260, background: '#16281e',
          border: '1px solid #2a4035', borderRadius: 14,
          padding: 16, zIndex: 100,
          boxShadow: '0 8px 32px rgba(0,0,0,0.5)',
          maxHeight: 380, overflowY: 'auto',
        }}>
          <div style={{ fontSize: 11, color: '#4caf7d', fontWeight: 700, letterSpacing: '0.07em', marginBottom: 12 }}>
            PREVIOUS SESSIONS
          </div>
          {[...history].reverse().map((item, i) => (
            <button
              key={i}
              onClick={() => { onSelect(item.plan); setOpen(false) }}
              style={{
                width: '100%', background: '#0d1f14', border: '1px solid #2a4035',
                borderRadius: 8, padding: '10px 12px', marginBottom: 8,
                cursor: 'pointer', textAlign: 'left',
              }}
            >
              <div style={{ fontSize: 12, fontWeight: 700, color: '#e8f0eb' }}>
                {item.profile.goal}
              </div>
              <div style={{ fontSize: 11, color: '#4a6b58', marginTop: 2 }}>
                {item.profile.age}y · {item.profile.weight_kg}kg · {item.profile.activity_level}
              </div>
              <div style={{ fontSize: 11, color: '#4caf7d', marginTop: 2 }}>
                {item.plan.dailyCalories} kcal/day
              </div>
            </button>
          ))}
        </div>
      )}
    </>
  )
}
