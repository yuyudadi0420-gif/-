import React, { useEffect, useState, useCallback } from 'react'
import { membersAPI } from '../api'

export default function Members() {
  const [members, setMembers] = useState([])
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ phone: '', name: '' })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    membersAPI.list(search ? { search } : {}).then(r => setMembers(r.data)).finally(() => setLoading(false))
  }, [search])

  useEffect(() => { load() }, [load])

  const handleCreate = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await membersAPI.create(form)
      setShowModal(false)
      setForm({ phone: '', name: '' })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || '创建会员失败')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <span className="card-title">👤 会员管理</span>
          <div className="flex-gap">
            <input value={search} onChange={e => setSearch(e.target.value)} placeholder="搜索手机号/姓名" style={{ width: 200 }} />
            <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ 新增会员</button>
          </div>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : members.length === 0 ? (
            <div className="empty-state"><div className="icon">👤</div><div>暂无会员</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>手机号</th>
                  <th>姓名</th>
                  <th className="text-right">积分</th>
                  <th className="text-right">累计消费</th>
                  <th>注册时间</th>
                </tr>
              </thead>
              <tbody>
                {members.map(m => (
                  <tr key={m.id}>
                    <td className="fw-bold">{m.phone}</td>
                    <td>{m.name || '-'}</td>
                    <td className="text-right" style={{ color: 'var(--primary)' }}>{m.points}</td>
                    <td className="text-right">¥{m.total_spent.toFixed(2)}</td>
                    <td className="text-sm text-muted">{new Date(m.created_at).toLocaleString('zh-CN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay">
          <div className="modal">
            <div className="modal-header">
              <div className="modal-title">新增会员</div>
              <button className="modal-close" onClick={() => setShowModal(false)}>✕</button>
            </div>
            <form onSubmit={handleCreate}>
              <div className="modal-body">
                <div className="form-group">
                  <label>手机号 *</label>
                  <input required value={form.phone} onChange={e => setForm(f => ({ ...f, phone: e.target.value }))} placeholder="输入手机号" />
                </div>
                <div className="form-group">
                  <label>姓名</label>
                  <input value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} placeholder="选填" />
                </div>
                {error && <div className="text-sm text-danger">{error}</div>}
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>取消</button>
                <button type="submit" className="btn btn-primary" disabled={saving}>{saving ? '保存中...' : '保存'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
