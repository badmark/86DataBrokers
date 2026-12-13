import { useState, FormEvent } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../lib/api'

export default function Register() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/auth/register', { email, password, display_name: displayName || null })
      navigate('/login')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed')
    }
  }

  return (
    <div style={cardStyle}>
      <h2 style={{ marginBottom: 16 }}>Create Account</h2>
      {error && <div style={errorStyle}>{error}</div>}
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        <input style={inputStyle} type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input style={inputStyle} type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
        <input style={inputStyle} type="text" placeholder="Display name (optional)" value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
        <button style={btnStyle} type="submit">Register</button>
      </form>
      <p style={{ marginTop: 12, fontSize: 14 }}>
        Have an account? <Link to="/login">Sign in</Link>
      </p>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  maxWidth: 400, margin: '48px auto', background: '#161b22', padding: 24,
  borderRadius: 8, border: '1px solid #30363d',
}
const inputStyle: React.CSSProperties = {
  padding: '10px 12px', background: '#0d1117', border: '1px solid #30363d',
  borderRadius: 6, color: '#e1e4ea', fontSize: 15,
}
const btnStyle: React.CSSProperties = {
  padding: '10px 16px', background: '#238636', color: '#fff', border: 'none',
  borderRadius: 6, fontSize: 15, cursor: 'pointer', fontWeight: 600,
}
const errorStyle: React.CSSProperties = {
  background: '#f8514933', border: '1px solid #f85149', color: '#f85149',
  padding: '8px 12px', borderRadius: 6, marginBottom: 8, fontSize: 14,
}