/**
 * ProfileForm.jsx
 * User profile intake form.
 */

import { useState } from 'react'

const GOALS        = ['Weight Loss','Muscle Gain','General Wellness','Athletic Performance','Endurance']
const RESTRICTIONS = ['None','Vegetarian','Vegan','Gluten-Free','Dairy-Free','Halal','Keto','Paleo']
const ACTIVITY     = ['Sedentary','Lightly Active','Moderately Active','Very Active','Athlete']

const s = {
  label:  { fontSize: 11, fontWeight: 700, color: '#4caf7d', letterSpacing: '0.07em', textTransform: 'uppercase', display: 'block', marginBottom: 5 },
  input:  { width: '100%', background: '#0d1f14', border: '1px solid #2a4035', borderRadius: 8, padding: '10px 12px', color: '#e8f0eb', fontSize: 14, fontFamily: 'inherit', outline: 'none' },
  select: { width: '100%', background: '#0d1f14', border: '1px solid #2a4035', borderRadius: 8, padding: '10px 12px', color: '#e8f0eb', fontSize: 14, fontFamily: 'inherit', outline: 'none', cursor: 'pointer' },
  field:  { marginBottom: 14 },
}

export function ProfileForm({ onSubmit, loading }) {
  const [form, setForm] = useState({
    goal: '', age: '', weight_kg: '', height_cm: '',
    activity_level: '', dietary_restriction: 'None', notes: '',
  })

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const valid = form.goal && form.age && form.weight_kg &&
                form.height_cm && form.activity_level

  function handleSubmit(e) {
    e.preventDefault()
    if (!valid || loading) return
    onSubmit({
      goal:                form.goal,
      age:                 parseInt(form.age),
      weight_kg:           parseFloat(form.weight_kg),
      height_cm:           parseFloat(form.height_cm),
      activity_level:      form.activity_level,
      dietary_restriction: form.dietary_restriction,
      notes:               form.notes || undefined,
    })
  }

  return (
    <form onSubmit={handleSubmit}>
      {/* Goal */}
      <div style={s.field}>
        <label style={s.label}>Your Goal</label>
        <select style={s.select} value={form.goal} onChange={e => set('goal', e.target.value)}>
          <option value="" disabled>Select your goal…</option>
          {GOALS.map(g => <option key={g}>{g}</option>)}
        </select>
      </div>

      {/* Age / Weight / Height */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 12, marginBottom: 14 }}>
        {[['age','Age (yrs)','25'],['weight_kg','Weight (kg)','70'],['height_cm','Height (cm)','175']].map(([k, label, ph]) => (
          <div key={k}>
            <label style={s.label}>{label}</label>
            <input
              style={s.input} type="number" placeholder={ph}
              value={form[k]} onChange={e => set(k, e.target.value)}
            />
          </div>
        ))}
      </div>

      {/* Activity */}
      <div style={s.field}>
        <label style={s.label}>Activity Level</label>
        <select style={s.select} value={form.activity_level} onChange={e => set('activity_level', e.target.value)}>
          <option value="" disabled>Select activity level…</option>
          {ACTIVITY.map(a => <option key={a}>{a}</option>)}
        </select>
      </div>

      {/* Dietary restriction */}
      <div style={s.field}>
        <label style={s.label}>Dietary Restriction</label>
        <select style={s.select} value={form.dietary_restriction} onChange={e => set('dietary_restriction', e.target.value)}>
          {RESTRICTIONS.map(r => <option key={r}>{r}</option>)}
        </select>
      </div>

      {/* Notes */}
      <div style={s.field}>
        <label style={s.label}>Additional Notes (optional)</label>
        <textarea
          style={{ ...s.input, resize: 'none', lineHeight: 1.5 }}
          rows={2}
          placeholder="e.g. lower back injury, prefer morning workouts, no seafood…"
          value={form.notes}
          onChange={e => set('notes', e.target.value)}
        />
      </div>

      {/* Submit */}
      <button
        type="submit"
        disabled={!valid || loading}
        style={{
          width: '100%', padding: '13px', borderRadius: 10, border: 'none',
          background: valid && !loading ? '#4caf7d' : '#1e3828',
          color:      valid && !loading ? '#0a1a12' : '#3a5a44',
          fontWeight: 700, fontSize: 15, cursor: valid && !loading ? 'pointer' : 'not-allowed',
          transition: 'all 0.2s', fontFamily: 'inherit',
        }}
      >
        {loading ? 'Generating…' : 'Generate My Plan →'}
      </button>
    </form>
  )
}
