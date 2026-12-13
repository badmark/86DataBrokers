export interface Profile {
  id: string
  label: string
  created_at: string
  pii?: Record<string, unknown>
}

export interface Broker {
  id: string
  slug: string
  name: string
  category: string | null
  website: string | null
  opt_out_url: string | null
  notes: string | null
  enabled: boolean
}

export interface Job {
  id: string
  profile_id: string
  broker_id: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'needs_manual'
  attempts: number
  last_error: string | null
  result_summary: string | null
  created_at: string
  completed_at: string | null
}