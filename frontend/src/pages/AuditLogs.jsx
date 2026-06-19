import React, { useEffect, useState, useCallback } from 'react'
import { auditAPI } from '../api'

const actionLabel = {
  create: { label: '新增', cls: 'badge-success' },
  update: { label: '编辑', cls: 'badge-primary' },
  delete: { label: '下架', cls: 'badge-danger' },
  adjust: { label: '库存调整', cls: 'badge-warning' },
  approve: { label: '审批', cls: 'badge-primary' },
  complete: { label: '完成调拨', cls: 'badge-success' },
  cancel: { label: '取消', cls: 'badge-gray' },
}

const resourceLabel = {
  product: '商品',
  store: '门店',
  user: '用户',
  inventory: '库存',
  transfer: '调拨单',
}

export default function AuditLogs() {
  const [logs, setLogs] = useState([])
  const [actionFilter, setActionFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    auditAPI.list(actionFilter ? { action: actionFilter } : {})
      .then(r => setLogs(r.data))
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
  }, [actionFilter])

  useEffect(() => { load() }, [load])

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <span className="card-title">操作日志</span>
          <div className="flex-gap">
            {['', 'create', 'update', 'delete', 'adjust', 'approve', 'complete', 'cancel'].map(a => (
              <button key={a} className={`btn btn-sm ${actionFilter === a ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setActionFilter(a)}>
                {a === '' ? '全部' : (actionLabel[a]?.label || a)}
              </button>
            ))}
          </div>
        </div>
        {error && <div className="alert alert-danger" style={{ margin: '12px 20px 0' }}>{error}</div>}
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : logs.length === 0 ? (
            <div className="empty-state"><div className="icon">📜</div><div>暂无操作记录</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>时间</th>
                  <th>操作人</th>
                  <th>操作</th>
                  <th>对象</th>
                  <th>详情</th>
                </tr>
              </thead>
              <tbody>
                {logs.map(l => (
                  <tr key={l.id}>
                    <td className="text-sm text-muted">{new Date(l.created_at).toLocaleString('zh-CN')}</td>
                    <td className="fw-bold">{l.username || '-'}</td>
                    <td><span className={`badge ${actionLabel[l.action]?.cls || 'badge-gray'}`}>{actionLabel[l.action]?.label || l.action}</span></td>
                    <td>{resourceLabel[l.resource_type] || l.resource_type}{l.resource_id ? ` #${l.resource_id}` : ''}</td>
                    <td className="text-sm text-muted">{l.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
