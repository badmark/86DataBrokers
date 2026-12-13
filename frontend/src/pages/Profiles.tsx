import { useEffect, useState, FormEvent } from 'react'
import { Link } from 'react-router-dom'
import api from '../lib/api'
import type { Profile } from '../lib/types'

export default function Profiles() {
  const [profiles, setProfiles] = useState<Profile[]>([])
  const [showForm, setShowForm] = useState(false)
  const [label, setLabel] = useState('')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [error, setError] = useState('')

  const load = () => api.get('/profiles').then((r) => setProfiles(r.data))
  useEffect(() => { load() }, [])

  const create = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/profiles', {
        label,
        pii: { full_name: fullName, email: email || null },
      })
      setShowForm(false)
      setLabel('')
      setFullName('')
      setEmail('')
      load()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create profile')
    }
  }

  const remove = async (id: string) => {
    if (!confirm('Delete this profile?')) return
    await api.delete(`/profiles/${id}`)
    load()
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1>Profiles</h1>
        <button onClick={() => setShowForm(true)} style={btnPrimary}>+ New Profile</button>
      </div>

      {showForm && (
        <div style={cardStyle}>
          <h3 style={{ marginBottom: 12 }}>Create Profile</h3>
          {error && <div style={{ color: '#f85149', marginBottom: 8, fontSize: 14 }}>{error}</div>}
          <form onSubmit={create} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <input style={inputStyle} placeholder="Profile label (e.g. 'Home')" value={label} onChange={(e) => setLabel(e.target.value)} required />
            <input style={inputStyle} placeholder="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
            <input style={inputStyle} type="email" placeholder="Email (optional)" value={email} onChange={(e) => setEmail(e.target.value)} />
            <div style={{ display: 'flex', gap: 8 }}>
              <button style={btnPrimary} type="submit">Create</button>
              <button style={btnSecondary} type="button" onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div style={{ display: 'grid', gap: 12 }}>
        {profiles.map((p) => (
          <div key={p.id} style={{ ...cardStyle, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <Link to={`/profiles/${p.id}`} style={{ fontWeight: 600, fontSize: 16 }}>{p.label}</Link>
              <div style={{ fontSize: 13, color: '#8b949e' }}>Created {new Date(p.created_at).toLocaleDateString()}</div>
            </div>
            <button onClick={() => remove(p.id)} style={btnDanger}>Delete</button>
          </div>
        ))}
        {profiles.length === 0 && !showForm && (
          <p style={{ color: '#8b949e' }}>No profiles yet. Create one to get started.</p>
        )}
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
const btnPrimary: React.CSSProperties = {
  padding: '8px 16px', background: '#238636', color: '#fff', border: 'none',
  borderRadius: 6, cursor: 'pointer', fontSize: 14, fontWeight: 600,
}
const btnSecondary: React.CSSProperties = {
  padding: '8px 16px', background: 'transparent', border: '1px solid #30363d',
  color: '#e1e4ea', borderRadius: 6, cursor: 'pointer', fontSize: 14,
}
const btnDanger: React.CSSProperties = {
  padding: '6px 12px', background: '#da3633', color: '#fff', border: 'none',
  borderRadius: 6, cursor: 'pointer', fontSize: 13,
}