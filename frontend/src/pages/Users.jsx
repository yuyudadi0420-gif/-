import React, { useEffect, useState, useCallback } from 'react'
import { authAPI } from '../api'
import { useStore } from '../context/StoreContext'

const roleLabel = { admin: '总部管理员', staff: '门店员工' }

function UserModal({ stores, onSave, onClose }) {
  const [form, setForm] = useState({ username: '', password: '', full_name: '', role: 'staff', store_id: '' })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.role === 'staff' && !form.store_id) {
      setError('门店员工必须选择所属门店')
      return
    }
    setSaving(true)
    try {
      await onSave({
        ...form,
        store_id: form.role === 'staff' ? Number(form.store_id) : null,
      })
    } catch (err) {
      setError(err.response?.data?.detail || '创建失败')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <div className="modal-title">新增用户</div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {error && <div className="alert alert-danger mb-4">{error}</div>}
            <div className="form-group">
              <label>用户名 *</label>
              <input required value={form.username} onChange={e => set('username', e.target.value)} placeholder="登录用户名" />
            </div>
            <div className="form-group">
              <label>密码 *</label>
              <input required type="password" value={form.password} onChange={e => set('password', e.target.value)} placeholder="登录密码" />
            </div>
            <div className="form-group">
              <label>姓名</label>
              <input value={form.full_name} onChange={e => set('full_name', e.target.value)} placeholder="选填" />
            </div>
            <div className="input-row">
              <div className="form-group">
                <label>角色</label>
                <select value={form.role} onChange={e => set('role', e.target.value)}>
                  <option value="staff">门店员工</option>
                  <option value="admin">总部管理员</option>
                </select>
              </div>
              {form.role === 'staff' && (
                <div className="form-group">
                  <label>所属门店 *</label>
                  <select value={form.store_id} onChange={e => set('store_id', e.target.value)}>
                    <option value="">请选择门店</option>
                    {stores.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                  </select>
                </div>
              )}
            </div>
          </div>
          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn btn-primary" disabled={saving}>{saving ? '保存中...' : '保存'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function Users() {
  const { stores } = useStore()
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modal, setModal] = useState(false)

  const load = useCallback(() => {
    setLoading(true)
    authAPI.listUsers()
      .then(r => setUsers(r.data))
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => { load() }, [load])

  const handleSave = async (data) => {
    await authAPI.createUser(data)
    setModal(false)
    load()
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <span className="card-title">用户列表</span>
          <button className="btn btn-primary" onClick={() => setModal(true)}>+ 新增用户</button>
        </div>
        {error && <div className="alert alert-danger" style={{ margin: '12px 20px 0' }}>{error}</div>}
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : users.length === 0 ? (
            <div className="empty-state"><div className="icon">👥</div><div>暂无用户</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>用户名</th>
                  <th>姓名</th>
                  <th>角色</th>
                  <th>所属门店</th>
                  <th>状态</th>
                  <th>创建时间</th>
                </tr>
              </thead>
              <tbody>
                {users.map(u => (
                  <tr key={u.id}>
                    <td className="fw-bold">{u.username}</td>
                    <td>{u.full_name || '-'}</td>
                    <td><span className={`badge ${u.role === 'admin' ? 'badge-primary' : 'badge-gray'}`}>{roleLabel[u.role] || u.role}</span></td>
                    <td>{u.store ? u.store.name : '-'}</td>
                    <td>{u.is_active ? <span className="badge badge-success">启用</span> : <span className="badge badge-gray">停用</span>}</td>
                    <td className="text-sm text-muted">{new Date(u.created_at).toLocaleString('zh-CN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {modal && (
        <UserModal stores={stores} onSave={handleSave} onClose={() => setModal(false)} />
      )}
    </div>
  )
}
