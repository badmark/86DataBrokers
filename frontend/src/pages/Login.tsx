import { useState, FormEvent } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../lib/api'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      const form = new URLSearchParams()
      form.append('username', email)
      form.append('password', password)
      const { data } = await api.post('/auth/token', form, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      })
      localStorage.setItem('dq_token', data.access_token)
      navigate('/')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed')
    }
  }

  return (
    <div style={cardStyle}>
      <h2 style={{ marginBottom: 16 }}>Sign In</h2>
      {error && <div style={errorStyle}>{error}</div>}
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        <input style={inputStyle} type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input style={inputStyle} type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        <button style={btnStyle} type="submit">Sign In</button>
      </form>
      <p style={{ marginTop: 12, fontSize: 14 }}>
        No account? <Link to="/register">Register</Link>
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