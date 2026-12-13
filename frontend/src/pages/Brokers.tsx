import { useEffect, useState } from 'react'
import api from '../lib/api'
import type { Broker } from '../lib/types'

export default function Brokers() {
  const [brokers, setBrokers] = useState<Broker[]>([])
  const [filter, setFilter] = useState('')

  useEffect(() => {
    api.get('/brokers').then((r) => setBrokers(r.data))
  }, [])

  const filtered = brokers.filter(
    (b) =>
      b.name.toLowerCase().includes(filter.toLowerCase()) ||
      (b.category || '').toLowerCase().includes(filter.toLowerCase()),
  )

  const categories = Array.from(new Set(brokers.map((b) => b.category).filter(Boolean)))

  return (
    <div>
      <h1 style={{ marginBottom: 16 }}>Data Brokers</h1>
      <input
        style={{ ...inputStyle, width: '100%', marginBottom: 16 }}
        placeholder="Search brokers..."
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
      />
      {categories.length > 0 && (
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
          {categories.map((c) => (
            <span key={c} style={tagStyle}>{c}</span>
          ))}
        </div>
      )}
      <div style={{ display: 'grid', gap: 8 }}>
        {filtered.map((b) => (
          <div key={b.id} style={cardStyle}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <div style={{ fontWeight: 600, fontSize: 16 }}>{b.name}</div>
                <div style={{ fontSize: 13, color: '#8b949e' }}>{b.category || 'Uncategorized'}</div>
                {b.notes && <div style={{ fontSize: 13, marginTop: 4, color: '#c9d1d9' }}>{b.notes}</div>}
              </div>
              <div style={{ display: 'flex', gap: 8 }}>
                {b.website && <a href={b.website} target="_blank" rel="noopener" style={linkStyle}>Website</a>}
                {b.opt_out_url && <a href={b.opt_out_url} target="_blank" rel="noopener" style={linkStyle}>Opt-out</a>}
              </div>
            </div>
          </div>
        ))}
        {filtered.length === 0 && <p style={{ color: '#8b949e' }}>No brokers found.</p>}
      </div>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  background: '#161b22', padding: 16, borderRadius: 8, border: '1px solid #30363d',
}
const inputStyle: React.CSSProperties = {
  padding: '10px 12px', background: '#0d1117', border: '1px solid #30363d',
  borderRadius: 6, color: '#e1e4ea', fontSize: 15,
}
const tagStyle: React.CSSProperties = {
  padding: '4px 10px', background: '#21262d', borderRadius: 12, fontSize: 13, color: '#8b949e',
}
const linkStyle: React.CSSProperties = {
  padding: '6px 12px', border: '1px solid #30363d', borderRadius: 6, fontSize: 13, color: '#60a5fa',
}