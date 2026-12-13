import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../lib/api'
import type { Job } from '../lib/types'

export default function Dashboard() {
  const [stats, setStats] = useState({ profiles: 0, brokers: 0, pending: 0, completed: 0 })

  useEffect(() => {
    Promise.all([
      api.get('/profiles'),
      api.get('/brokers'),
      api.get('/jobs'),
    ]).then(([p, b, j]) => {
      const jobs: Job[] = j.data
      setStats({
        profiles: p.data.length,
        brokers: b.data.length,
        pending: jobs.filter((x) => x.status === 'pending' || x.status === 'running').length,
        completed: jobs.filter((x) => x.status === 'completed').length,
      })
    })
  }, [])

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>Dashboard</h1>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16 }}>
        <StatCard label="Profiles" value={stats.profiles} color="#60a5fa" link="/profiles" />
        <StatCard label="Brokers" value={stats.brokers} color="#a78bfa" link="/brokers" />
        <StatCard label="Pending Jobs" value={stats.pending} color="#f59e0b" link="/jobs" />
        <StatCard label="Completed" value={stats.completed} color="#22c55e" link="/jobs" />
      </div>
      <div style={{ marginTop: 32, background: '#161b22', padding: 20, borderRadius: 8, border: '1px solid #30363d' }}>
        <h3>Getting Started</h3>
        <ol style={{ marginTop: 8, paddingLeft: 20, lineHeight: 2 }}>
          <li><Link to="/profiles">Create a profile</Link> with your PII (name, email, addresses)</li>
          <li><Link to="/brokers">Browse data brokers</Link> and select which ones to opt out of</li>
          <li>Jobs will be processed automatically by the background worker</li>
          <li>Check <Link to="/jobs">Jobs</Link> for status and results</li>
        </ol>
      </div>
    </div>
  )
}

function StatCard({ label, value, color, link }: { label: string; value: number; color: string; link: string }) {
  return (
    <Link to={link} style={{ textDecoration: 'none' }}>
      <div style={{ background: '#161b22', padding: 20, borderRadius: 8, border: '1px solid #30363d', textAlign: 'center' }}>
        <div style={{ fontSize: 32, fontWeight: 700, color }}>{value}</div>
        <div style={{ fontSize: 14, color: '#8b949e', marginTop: 4 }}>{label}</div>
      </div>
    </Link>
  )
}