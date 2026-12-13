import { useEffect, useState, FormEvent } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import api from '../lib/api'
import type { Broker, Job, Profile } from '../lib/types'

export default function ProfileDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [profile, setProfile] = useState<Profile | null>(null)
  const [brokers, setBrokers] = useState<Broker[]>([])
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    api.get(`/profiles/${id}`).then((r) => setProfile(r.data))
    api.get('/brokers').then((r) => setBrokers(r.data))
  }, [id])

  const toggle = (bid: string) => {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(bid)) next.delete(bid)
      else next.add(bid)
      return next
    })
  }

  const selectAll = () => {
    if (selected.size === brokers.length) setSelected(new Set())
    else setSelected(new Set(brokers.map((b) => b.id)))
  }

  const submit = async () => {
    if (!profile || selected.size === 0) return
    setSubmitting(true)
    try {
      await api.post('/jobs', { profile_id: profile.id, broker_ids: Array.from(selected) })
      navigate('/jobs')
    } finally {
      setSubmitting(false)
    }
  }

  if (!profile) return <div>Loading...</div>

  const pii = profile.pii || {}

  return (
    <div>
      <h1 style={{ marginBottom: 8 }}>{profile.label}</h1>
      <div style={cardStyle}>
        <h3 style={{ marginBottom: 8 }}>PII (decrypted)</h3>
        <pre style={{ fontSize: 13, color: '#8b949e', whiteSpace: 'pre-wrap' }}>
          {JSON.stringify(pii, null, 2)}
        </pre>
      </div>

      <div style={{ marginTop: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <h2>Select Brokers ({selected.size} selected)</h2>
          <div style={{ display: 'flex', gap: 8 }}>
            <button onClick={selectAll} style={btnSecondary}>{selected.size === brokers.length ? 'Deselect All' : 'Select All'}</button>
            <button onClick={submit} disabled={selected.size === 0 || submitting} style={btnPrimary}>
              {submitting ? 'Submitting...' : 'Start Removal'}
            </button>
          </div>
        </div>

        <div style={{ display: 'grid', gap: 8 }}>
          {brokers.map((b) => (
            <label key={b.id} style={{ ...cardStyle, display: 'flex', alignItems: 'center', gap: 12, cursor: 'pointer' }}>
              <input type="checkbox" checked={selected.has(b.id)} onChange={() => toggle(b.id)} />
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 600 }}>{b.name}</div>
                <div style={{ fontSize: 13, color: '#8b949e' }}>{b.category || 'Uncategorized'}</div>
              </div>
              {b.opt_out_url && (
                <a href={b.opt_out_url} target="_blank" rel="noopener noreferrer" style={{ fontSize: 13 }} onClick={(e) => e.stopPropagation()}>
                  Opt-out page ↗
                </a>
              )}
            </label>
          ))}
        </div>
      </div>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  background: '#161b22', padding: 16, borderRadius: 8, border: '1px solid #30363d',
}
const btnPrimary: React.CSSProperties = {
  padding: '8px 16px', background: '#238636', color: '#fff', border: 'none',
  borderRadius: 6, cursor: 'pointer', fontSize: 14, fontWeight: 600,
}
const btnSecondary: React.CSSProperties = {
  padding: '8px 16px', background: 'transparent', border: '1px solid #30363d',
  color: '#e1e4ea', borderRadius: 6, cursor: 'pointer', fontSize: 14,
}