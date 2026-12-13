import { useEffect, useState } from 'react'
import api from '../lib/api'
import type { Job } from '../lib/types'

const statusColors: Record<string, string> = {
  pending: '#f59e0b',
  running: '#3b82f6',
  completed: '#22c55e',
  failed: '#ef4444',
  needs_manual: '#a78bfa',
}

export default function Jobs() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [filter, setFilter] = useState<string>('')

  const load = () => api.get('/jobs').then((r) => setJobs(r.data))
  useEffect(() => {
    load()
    const interval = setInterval(load, 10000)
    return () => clearInterval(interval)
  }, [])

  const filtered = filter ? jobs.filter((j) => j.status === filter) : jobs

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Removal Jobs</h1>
      <div style={{ display: 'flex', gap: 8, marginBottom: 16, flexWrap: 'wrap' }}>
        {['', 'pending', 'running', 'completed', 'failed', 'needs_manual'].map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            style={{
              padding: '6px 12px', borderRadius: 6, border: '1px solid #30363d',
              background: filter === s ? '#21262d' : 'transparent',
              color: s ? statusColors[s] : '#e1e4ea', cursor: 'pointer', fontSize: 13,
            }}
          >
            {s || 'All'}
          </button>
        ))}
      </div>
      <div style={{ display: 'grid', gap: 8 }}>
        {filtered.map((j) => (
          <div key={j.id} style={cardStyle}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <span style={{ ...badgeStyle, background: statusColors[j.status] + '22', color: statusColors[j.status] }}>
                  {j.status}
                </span>
                <span style={{ marginLeft: 12, fontSize: 14, color: '#8b949e' }}>
                  Job {j.id.slice(0, 8)}...
                </span>
              </div>
              <div style={{ fontSize: 13, color: '#8b949e' }}>
                {j.completed_at ? new Date(j.completed_at).toLocaleString() : '—'}
              </div>
            </div>
            {j.result_summary && (
              <div style={{ marginTop: 8, fontSize: 14, color: '#c9d1d9' }}>{j.result_summary}</div>
            )}
            {j.last_error && (
              <div style={{ marginTop: 4, fontSize: 13, color: '#f85149' }}>{j.last_error}</div>
            )}
          </div>
        ))}
        {filtered.length === 0 && <p style={{ color: '#8b949e' }}>No jobs found.</p>}
      </div>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  background: '#161b22', padding: 16, borderRadius: 8, border: '1px solid #30363d',
}
const badgeStyle: React.CSSProperties = {
  padding: '3px 10px', borderRadius: 12, fontSize: 12, fontWeight: 600, textTransform: 'uppercase',
}