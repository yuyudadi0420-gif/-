import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'

export default function Login() {
  const { login } = useAuth()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(username, password)
    } catch (err) {
      setError(err.response?.data?.detail || '登录失败，请检查用户名和密码')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--gray-50)' }}>
      <div className="card" style={{ width: 360, padding: 32 }}>
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <div style={{ fontSize: 36 }}>🏪</div>
          <div style={{ fontSize: 18, fontWeight: 700, marginTop: 8 }}>智慧零售</div>
          <div className="text-sm text-muted">全国门店智能管理平台</div>
        </div>

        {error && <div className="alert alert-danger mb-4">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>用户名</label>
            <input value={username} onChange={e => setUsername(e.target.value)} placeholder="请输入用户名" required autoFocus />
          </div>
          <div className="form-group">
            <label>密码</label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="请输入密码" required />
          </div>
          <button type="submit" className="btn btn-primary w-full" style={{ justifyContent: 'center', padding: '10px' }} disabled={loading}>
            {loading ? '登录中...' : '登录'}
          </button>
        </form>

        <div className="text-sm text-muted" style={{ marginTop: 16, textAlign: 'center' }}>
          演示账号：admin / admin123（总部）<br />
          或 gz01 / 123456（门店员工）
        </div>
      </div>
    </div>
  )
}
