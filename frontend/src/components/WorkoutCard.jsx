/**
 * WorkoutCard.jsx
 * Expandable accordion card for a single workout day.
 */

import { useState } from 'react'

export function WorkoutCard({ workout, index }) {
  const [open, setOpen]     = useState(false)
  const isRest              = workout.exercises?.length === 0
  const dayIcon             = isRest ? '💤' : '🏋️'
  const focusColor          = isRest ? '#4a6b58' : '#4caf7d'

  return (
    <div style={{
      background: '#16281e', border: '1px solid #2a4035', borderRadius: 12,
      marginBottom: 8, overflow: 'hidden',
      animation: `fadeUp 0.4s ease both`,
      animationDelay: `${index * 0.06}s`,
    }}>
      {/* Header row — always visible */}
      <button
        onClick={() => !isRest && setOpen(o => !o)}
        style={{
          width: '100%', display: 'flex', justifyContent: 'space-between',
          alignItems: 'center', padding: '13px 16px',
          background: 'none', border: 'none', cursor: isRest ? 'default' : 'pointer',
          color: '#e8f0eb',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{
            width: 34, height: 34, background: isRest ? '#0d1f14' : '#1e3828',
            borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 16, flexShrink: 0,
          }}>
            {dayIcon}
          </span>
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontWeight: 700, fontSize: 14, color: '#e8f0eb' }}>{workout.day}</div>
            <div style={{ fontSize: 12, color: focusColor, marginTop: 1 }}>{workout.focus}</div>
          </div>
        </div>

        {!isRest && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span style={{ fontSize: 11, color: '#4a6b58' }}>
              {workout.exercises.length} exercises
            </span>
            <span style={{
              color: '#4a6b58', fontSize: 11,
              transform: open ? 'rotate(180deg)' : 'rotate(0)',
              transition: '0.2s',
            }}>▼</span>
          </div>
        )}
      </button>

      {/* Exercise table — shown when open */}
      {open && !isRest && (
        <div style={{ borderTop: '1px solid #2a4035', padding: '4px 16px 12px' }}>
          {/* Table header */}
          <div style={{
            display: 'grid', gridTemplateColumns: '1fr 80px 80px 60px',
            padding: '8px 0 4px', borderBottom: '1px solid #1e3828',
          }}>
            {['Exercise','Sets','Reps','Rest'].map(h => (
              <span key={h} style={{ fontSize: 10, color: '#3a5a44', fontWeight: 700, letterSpacing: '0.06em', textTransform: 'uppercase' }}>
                {h}
              </span>
            ))}
          </div>
          {/* Exercise rows */}
          {workout.exercises.map((ex, i) => (
            <div key={i} style={{
              display: 'grid', gridTemplateColumns: '1fr 80px 80px 60px',
              padding: '9px 0',
              borderBottom: i < workout.exercises.length - 1 ? '1px solid #1a2e20' : 'none',
            }}>
              <span style={{ fontSize: 13, color: '#c8ddd0', fontWeight: 500 }}>{ex.name}</span>
              <span style={{ fontSize: 13, color: '#8ba898' }}>{ex.sets}</span>
              <span style={{ fontSize: 13, color: '#8ba898' }}>{ex.reps}</span>
              <span style={{ fontSize: 13, color: '#4a6b58' }}>{ex.rest}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
