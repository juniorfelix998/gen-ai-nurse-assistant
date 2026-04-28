/**
 * StreamingIndicator.jsx
 * Shows live token stream while the model is generating.
 */

export function StreamingIndicator({ tokens, status }) {
  const isLoading   = status === 'loading'
  const isStreaming = status === 'streaming'

  if (!isLoading && !isStreaming) return null

  // Count how many JSON keys we've seen as a rough progress indicator
  const jsonKeys = (tokens.match(/"(meals|workouts|tips|summary|dailyCalories|hydration)"/g) || []).length
  const steps = ['Retrieving context…', 'Thinking…', 'Building meal plan…', 'Building workouts…', 'Finalising tips…']
  const stepLabel = steps[Math.min(jsonKeys, steps.length - 1)]

  return (
    <div style={{
      background: '#16281e', border: '1px solid #2a4035', borderRadius: 14,
      padding: '20px 22px',
    }}>
      {/* Animated dots */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 14 }}>
        <div style={{ display: 'flex', gap: 5 }}>
          {[0,1,2].map(i => (
            <span key={i} style={{
              width: 8, height: 8, borderRadius: '50%',
              background: '#4caf7d',
              animation: `pulse 1.2s ease-in-out ${i * 0.2}s infinite`,
            }} />
          ))}
        </div>
        <span style={{ color: '#4caf7d', fontSize: 13, fontWeight: 600 }}>
          {isLoading ? 'Connecting to Gemma-4-E2B…' : stepLabel}
        </span>
      </div>

      {/* Token preview */}
      {tokens && (
        <div style={{
          background: '#0d1f14', borderRadius: 8, padding: '10px 14px',
          fontFamily: 'monospace', fontSize: 11, color: '#4a8a60',
          maxHeight: 80, overflow: 'hidden', lineHeight: 1.5,
          maskImage: 'linear-gradient(to bottom, black 60%, transparent 100%)',
        }}>
          {tokens.slice(-300)}
          <span style={{ animation: 'blink 1s step-end infinite', color: '#4caf7d' }}>▋</span>
        </div>
      )}

      {/* Progress bar */}
      <div style={{ marginTop: 12, height: 3, background: '#0d1f14', borderRadius: 2, overflow: 'hidden' }}>
        <div style={{
          height: '100%', background: 'linear-gradient(90deg, #2d6b4a, #4caf7d)',
          width: `${Math.min((jsonKeys / 5) * 100, 90)}%`,
          transition: 'width 0.5s ease',
          borderRadius: 2,
        }} />
      </div>
    </div>
  )
}
