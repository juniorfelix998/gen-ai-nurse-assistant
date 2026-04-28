/**
 * PlanView.jsx
 * Renders the full plan: summary banner + tabbed meal/workout/tips panels.
 */

import { useState } from 'react'
import { MealCard }    from './MealCard'
import { WorkoutCard } from './WorkoutCard'
import { ExportButton } from './ExportButton'

function Tab({ label, active, onClick }) {
  return (
    <button onClick={onClick} style={{
      flex: 1, padding: '9px 4px', borderRadius: 8, border: '1px solid',
      borderColor: active ? '#4caf7d' : '#2a4035',
      background:  active ? '#1e3828' : '#16281e',
      color:       active ? '#4caf7d' : '#4a6b58',
      fontWeight: 700, fontSize: 12, cursor: 'pointer',
      letterSpacing: '0.05em', textTransform: 'uppercase',
      fontFamily: 'inherit', transition: 'all 0.15s',
    }}>
      {label}
    </button>
  )
}

export function PlanView({ plan, profile, onReset }) {
  const [tab, setTab] = useState('meals')

  // Total macros across meals
  const totalMacros = plan.meals.reduce(
    (acc, m) => ({
      protein: acc.protein + (m.macros?.protein ?? 0),
      carbs:   acc.carbs   + (m.macros?.carbs   ?? 0),
      fat:     acc.fat     + (m.macros?.fat     ?? 0),
    }),
    { protein: 0, carbs: 0, fat: 0 }
  )

  return (
    <div style={{ animation: 'fadeUp 0.4s ease' }}>

      {/* Summary banner */}
      <div style={{
        background: '#1e3828', border: '1px solid #2d6b4a',
        borderRadius: 14, padding: '18px 20px', marginBottom: 16,
      }}>
        <div style={{ fontSize: 10, color: '#4caf7d', fontWeight: 700, letterSpacing: '0.08em', marginBottom: 8 }}>
          YOUR PERSONALISED PLAN
        </div>
        <p style={{ fontSize: 14, color: '#c8ddd0', lineHeight: 1.7, margin: '0 0 14px' }}>
          {plan.summary}
        </p>

        {/* Stats row */}
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          {/* Calories */}
          <div style={{ background: '#0d1f14', borderRadius: 8, padding: '8px 14px', textAlign: 'center', flex: 1, minWidth: 80 }}>
            <div style={{ fontSize: 22, fontWeight: 800, color: '#f0c060' }}>{plan.dailyCalories}</div>
            <div style={{ fontSize: 10, color: '#4a6b58', letterSpacing: '0.06em' }}>KCAL/DAY</div>
          </div>
          {/* Macros */}
          {[['P', totalMacros.protein, '#4caf7d'], ['C', totalMacros.carbs, '#f0c060'], ['F', totalMacros.fat, '#5b9bd5']].map(([label, val, color]) => (
            <div key={label} style={{ background: '#0d1f14', borderRadius: 8, padding: '8px 14px', textAlign: 'center', flex: 1, minWidth: 60 }}>
              <div style={{ fontSize: 20, fontWeight: 800, color }}>{Math.round(val)}g</div>
              <div style={{ fontSize: 10, color: '#4a6b58', letterSpacing: '0.06em' }}>{label === 'P' ? 'PROTEIN' : label === 'C' ? 'CARBS' : 'FAT'}</div>
            </div>
          ))}
          {/* Hydration */}
          <div style={{ background: '#0d1f14', borderRadius: 8, padding: '8px 14px', flex: 2, minWidth: 120, display: 'flex', alignItems: 'center', gap: 6 }}>
            <span style={{ fontSize: 18 }}>💧</span>
            <span style={{ fontSize: 12, color: '#8ba898', lineHeight: 1.4 }}>{plan.hydration}</span>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: 6, marginBottom: 14 }}>
        <Tab label="🥗 Meals"    active={tab === 'meals'}    onClick={() => setTab('meals')}    />
        <Tab label="💪 Workouts" active={tab === 'workouts'} onClick={() => setTab('workouts')} />
        <Tab label="✦ Tips"      active={tab === 'tips'}     onClick={() => setTab('tips')}     />
      </div>

      {/* Tab content */}
      {tab === 'meals' && (
        <div>
          {plan.meals.map((meal, i) => <MealCard key={i} meal={meal} index={i} />)}
        </div>
      )}

      {tab === 'workouts' && (
        <div>
          {plan.workouts.map((w, i) => <WorkoutCard key={i} workout={w} index={i} />)}
        </div>
      )}

      {tab === 'tips' && (
        <div style={{ animation: 'fadeUp 0.3s ease' }}>
          {plan.tips.map((tip, i) => (
            <div key={i} style={{
              display: 'flex', gap: 14, background: '#16281e',
              border: '1px solid #2a4035', borderRadius: 12,
              padding: '14px 16px', marginBottom: 10,
              animation: `fadeUp 0.4s ease both`,
              animationDelay: `${i * 0.06}s`,
            }}>
              <span style={{
                width: 26, height: 26, background: '#1e3828',
                border: '1px solid #2d6b4a', borderRadius: '50%',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: 12, color: '#4caf7d', fontWeight: 800, flexShrink: 0,
              }}>{i + 1}</span>
              <p style={{ fontSize: 14, color: '#c8ddd0', lineHeight: 1.6, margin: 0 }}>{tip}</p>
            </div>
          ))}
        </div>
      )}

      {/* Export + Reset row */}
      <ExportButton plan={plan} profile={profile} />

      <button
        onClick={onReset}
        style={{
          marginTop: 8, width: '100%', padding: 11, background: 'none',
          border: '1px solid #2a4035', borderRadius: 10, color: '#4a6b58',
          cursor: 'pointer', fontSize: 13, fontFamily: 'inherit',
          transition: 'all 0.15s',
        }}
      >
        ← Generate New Plan
      </button>
    </div>
  )
}
