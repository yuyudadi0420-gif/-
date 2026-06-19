import React, { useEffect, useState, useCallback } from 'react'
import { transfersAPI } from '../api'
import { useStore } from '../context/StoreContext'
import { useAuth } from '../context/AuthContext'
import TransferMap from '../components/TransferMap'

const statusLabel = {
  suggested: { label: '待处理', cls: 'badge-warning' },
  approved: { label: '已批准·待执行', cls: 'badge-primary' },
  completed: { label: '已完成', cls: 'badge-success' },
  cancelled: { label: '已取消', cls: 'badge-gray' },
}

export default function Transfers() {
  const { stores } = useStore()
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin'
  const [recommendations, setRecommendations] = useState([])
  const [transfers, setTransfers] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(null)
  const [lastUpdated, setLastUpdated] = useState(null)

  const load = useCallback((silent = false) => {
    if (!silent) setLoading(true)
    Promise.all([
      transfersAPI.recommendations(),
      transfersAPI.list(statusFilter ? { status: statusFilter } : {}),
    ]).then(([r, t]) => {
      setRecommendations(r.data)
      setTransfers(t.data)
      setLastUpdated(new Date())
    }).finally(() => setLoading(false))
  }, [statusFilter])

  useEffect(() => { load() }, [load])

  useEffect(() => {
    const timer = setInterval(() => load(true), 30000)
    return () => clearInterval(timer)
  }, [load])

  const handleCreate = async (rec, idx) => {
    setCreating(idx)
    try {
      await transfersAPI.create({
        product_id: rec.product_id,
        from_store_id: rec.from_store_id,
        to_store_id: rec.to_store_id,
        quantity: rec.quantity,
        note: rec.reason,
      })
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '生成调拨单失败')
    } finally {
      setCreating(null)
    }
  }

  const handleStatusChange = async (transfer, status) => {
    if (status === 'completed' && !confirm('确认该调拨已实际完成？这将更新两家门店的库存。')) return
    try {
      await transfersAPI.updateStatus(transfer.id, status)
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '操作失败')
    }
  }

  return (
    <div>
      <div className="card mb-4">
        <div className="card-header">
          <span className="card-title">🗺️ 全国库存调拨流向</span>
          <span className="text-sm text-muted">
            🔄 每30秒自动刷新{lastUpdated ? ` · 上次更新 ${lastUpdated.toLocaleTimeString('zh-CN')}` : ''}
          </span>
        </div>
        <div style={{ padding: '8px 16px 16px' }}>
          {recommendations.length === 0 && !loading ? (
            <div className="empty-state"><div className="icon">✅</div><div>暂无调拨建议，各门店库存分布均衡</div></div>
          ) : (
            <TransferMap recommendations={recommendations} stores={stores} />
          )}
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">
          <span className="card-title">🧠 智能调拨建议</span>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : recommendations.length === 0 ? (
            <div className="empty-state"><div className="icon">✅</div><div>暂无调拨建议，各门店库存分布均衡</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>商品</th>
                  <th>调出门店</th>
                  <th>调入门店</th>
                  <th className="text-right">建议数量</th>
                  <th>建议原因</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {recommendations.map((rec, idx) => (
                  <tr key={idx}>
                    <td className="fw-bold">{rec.product_name}</td>
                    <td>{rec.from_store_name}</td>
                    <td>{rec.to_store_name}</td>
                    <td className="text-right fw-bold" style={{ color: 'var(--primary)' }}>{rec.quantity} {rec.unit}</td>
                    <td className="text-sm text-muted">{rec.reason}</td>
                    <td>
                      <button className="btn btn-primary btn-sm" disabled={creating === idx} onClick={() => handleCreate(rec, idx)}>
                        {creating === idx ? '生成中...' : '生成调拨单'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">调拨单管理</span>
          <div className="flex-gap">
            {['', 'suggested', 'approved', 'completed', 'cancelled'].map(s => (
              <button key={s} className={`btn btn-sm ${statusFilter === s ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setStatusFilter(s)}>
                {s === '' ? '全部' : statusLabel[s].label}
              </button>
            ))}
          </div>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : transfers.length === 0 ? (
            <div className="empty-state"><div className="icon">🚚</div><div>暂无调拨单</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>商品</th>
                  <th>调出门店</th>
                  <th>调入门店</th>
                  <th className="text-right">数量</th>
                  <th>状态</th>
                  <th>备注</th>
                  <th>创建时间</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {transfers.map(t => {
                  const s = statusLabel[t.status] || { label: t.status, cls: 'badge-gray' }
                  return (
                    <tr key={t.id}>
                      <td className="fw-bold">{t.product?.name}</td>
                      <td>{t.from_store?.name}</td>
                      <td>{t.to_store?.name}</td>
                      <td className="text-right">{t.quantity} {t.product?.unit}</td>
                      <td><span className={`badge ${s.cls}`}>{s.label}</span></td>
                      <td className="text-sm text-muted">{t.note || '-'}</td>
                      <td className="text-sm text-muted">{new Date(t.created_at).toLocaleString('zh-CN')}</td>
                      <td>
                        {(() => {
                          const isRelatedStaff = !isAdmin && user?.store_id != null &&
                            (user.store_id === t.from_store_id || user.store_id === t.to_store_id)
                          const canManage = isAdmin || isRelatedStaff

                          if (t.status === 'suggested') {
                            return (
                              <div className="flex-gap">
                                {isAdmin && <button className="btn btn-success btn-sm" onClick={() => handleStatusChange(t, 'approved')}>批准</button>}
                                {canManage && <button className="btn btn-danger btn-sm" onClick={() => handleStatusChange(t, 'cancelled')}>取消</button>}
                                {!isAdmin && !canManage && '-'}
                              </div>
                            )
                          }
                          if (t.status === 'approved') {
                            return canManage ? (
                              <div className="flex-gap">
                                <button className="btn btn-success btn-sm" onClick={() => handleStatusChange(t, 'completed')}>完成</button>
                                <button className="btn btn-danger btn-sm" onClick={() => handleStatusChange(t, 'cancelled')}>取消</button>
                              </div>
                            ) : '-'
                          }
                          return '-'
                        })()}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
