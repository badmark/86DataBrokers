import { Routes, Route, Navigate, Link, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Profiles from './pages/Profiles'
import ProfileDetail from './pages/ProfileDetail'
import Brokers from './pages/Brokers'
import Jobs from './pages/Jobs'

export default function App() {
  const [authed, setAuthed] = useState(!!localStorage.getItem('dq_token'))
  const navigate = useNavigate()

  useEffect(() => {
    setAuthed(!!localStorage.getItem('dq_token'))
  }, [])

  const logout = () => {
    localStorage.removeItem('dq_token')
    setAuthed(false)
    navigate('/login')
  }

  return (
    <div style={{ minHeight: '100vh' }}>
      <nav style={navStyle}>
        <Link to="/" style={logoStyle}>DataBreachShield</Link>
        <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
          {authed ? (
            <>
              <Link to="/profiles">Profiles</Link>
              <Link to="/brokers">Brokers</Link>
              <Link to="/jobs">Jobs</Link>
              <button onClick={logout} style={btnStyleSecondary}>Logout</button>
            </>
          ) : (
            <>
              <Link to="/login">Login</Link>
              <Link to="/register">Register</Link>
            </>
          )}
        </div>
      </nav>
      <main style={{ maxWidth: 1100, margin: '0 auto', padding: '24px 16px' }}>
        <Routes>
          <Route path="/" element={authed ? <Dashboard /> : <Navigate to="/login" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/profiles" element={authed ? <Profiles /> : <Navigate to="/login" />} />
          <Route path="/profiles/:id" element={authed ? <ProfileDetail /> : <Navigate to="/login" />} />
          <Route path="/brokers" element={authed ? <Brokers /> : <Navigate to="/login" />} />
          <Route path="/jobs" element={authed ? <Jobs /> : <Navigate to="/login" />} />
        </Routes>
      </main>
    </div>
  )
}

const navStyle: React.CSSProperties = {
  display: 'flex', justifyContent: 'space-between', alignItems: 'center',
  padding: '12px 24px', background: '#161b22', borderBottom: '1px solid #30363d',
}
const logoStyle: React.CSSProperties = {
  fontSize: 20, fontWeight: 700, color: '#60a5fa', textDecoration: 'none',
}
const btnStyleSecondary: React.CSSProperties = {
  background: 'transparent', border: '1px solid #30363d', color: '#e1e4ea',
  padding: '6px 14px', borderRadius: 6, cursor: 'pointer', fontSize: 14,
}