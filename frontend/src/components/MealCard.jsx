/**
 * MealCard.jsx
 */

function MacroBar({ label, value, max, color }) {
  const pct = Math.min((value / max) * 100, 100)
  return (
    <div style={{ marginBottom: 5 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#6b8070', marginBottom: 3 }}>
        <span>{label}</span>
        <span style={{ color: '#aac4b0' }}>{value}g</span>
      </div>
      <div style={{ height: 4, background: '#0d1f14', borderRadius: 2, overflow: 'hidden' }}>
        <div style={{
          width: `${pct}%`, height: '100%', background: color,
          borderRadius: 2, transition: 'width 0.8s cubic-bezier(.4,0,.2,1)',
        }} />
      </div>
    </div>
  )
}

const MEAL_ICONS = { Breakfast: '☀️', Lunch: '🌿', Dinner: '🌙', Snack: '⚡' }
const MACRO_COLORS = { protein: '#4caf7d', carbs: '#f0c060', fat: '#5b9bd5' }

export function MealCard({ meal, index }) {
  return (
    <div style={{
      background: '#16281e', border: '1px solid #2a4035', borderRadius: 12,
      padding: '16px 18px', marginBottom: 10,
      animation: `fadeUp 0.4s ease both`,
      animationDelay: `${index * 0.06}s`,
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12 }}>
        <div>
          <div style={{ fontSize: 11, color: '#4caf7d', fontWeight: 700, letterSpacing: '0.07em', textTransform: 'uppercase', marginBottom: 3 }}>
            {MEAL_ICONS[meal.time] || '🍽️'} {meal.time}
          </div>
          <div style={{ fontSize: 16, fontWeight: 700, color: '#e8f0eb', marginBottom: 4 }}>{meal.name}</div>
          <div style={{ fontSize: 13, color: '#6b8070', lineHeight: 1.5 }}>{meal.description}</div>
        </div>
        <div style={{ textAlign: 'right', flexShrink: 0, marginLeft: 14 }}>
          <div style={{ fontSize: 24, fontWeight: 800, color: '#f0c060', lineHeight: 1 }}>{meal.calories}</div>
          <div style={{ fontSize: 10, color: '#4a6b58', letterSpacing: '0.06em' }}>KCAL</div>
        </div>
      </div>
      <MacroBar label="Protein" value={meal.macros?.protein ?? 0} max={60}  color={MACRO_COLORS.protein} />
      <MacroBar label="Carbs"   value={meal.macros?.carbs   ?? 0} max={100} color={MACRO_COLORS.carbs}   />
      <MacroBar label="Fat"     value={meal.macros?.fat     ?? 0} max={50}  color={MACRO_COLORS.fat}     />
    </div>
  )
}
