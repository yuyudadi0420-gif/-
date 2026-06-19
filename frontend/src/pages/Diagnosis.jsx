import React, { useEffect, useState } from 'react'
import { diagnosisAPI } from '../api'
import { useStore } from '../context/StoreContext'

const statusInfo = {
  normal: { label: '正常', cls: 'badge-success', icon: '✅' },
  warning: { label: '关注', cls: 'badge-warning', icon: '⚠️' },
  alert: { label: '异常', cls: 'badge-danger', icon: '🚨' },
}

export default function Diagnosis() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!currentStoreId) return
    setLoading(true)
    diagnosisAPI.get({ store_id: currentStoreId })
      .then(r => setData(r.data))
      .finally(() => setLoading(false))
  }, [currentStoreId])

  if (storeLoading || loading) return <div className="loading">加载中...</div>

  if (!currentStoreId) {
    return (
      <div className="empty-state">
        <div className="icon">🤖</div>
        <div>请先在顶部选择一个具体门店/仓库以查看销售异动诊断</div>
      </div>
    )
  }

  if (!data) return null

  const s = statusInfo[data.status]

  return (
    <div>
      <div className="text-muted text-sm mb-4">当前门店：{currentStore?.name}</div>

      <div className="stats-grid mb-4" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
        <div className="stat-card">
          <div className="stat-label">诊断日期</div>
          <div className="stat-value" style={{ fontSize: 20 }}>{data.date} ({data.weekday})</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">销售总额 vs 近4周同期均值</div>
          <div className="stat-value" style={{ color: data.total_change_pct >= 0 ? 'var(--success)' : 'var(--danger)' }}>
            {data.total_change_pct >= 0 ? '↑' : '↓'} {Math.abs(data.total_change_pct)}%
          </div>
          <div className="stat-sub">¥{data.yesterday_total.toFixed(2)} vs ¥{data.avg_total.toFixed(2)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">诊断状态</div>
          <div className="stat-value"><span className={`badge ${s.cls}`}>{s.icon} {s.label}</span></div>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">
          <span className="card-title">🤖 AI 诊断报告</span>
        </div>
        <div style={{ padding: '12px 16px', lineHeight: 1.8 }}>
          {data.narrative}
        </div>
      </div>

      {data.items.length > 0 && (
        <div className="card">
          <div className="card-header">
            <span className="card-title">📊 异动商品明细</span>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>商品</th>
                  <th className="text-right">当日销量</th>
                  <th className="text-right">近4周同期均值</th>
                  <th className="text-right">变化幅度</th>
                  <th className="text-right">当前库存</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map(item => (
                  <tr key={item.product_id}>
                    <td className="fw-bold">{item.product_name}</td>
                    <td className="text-right">{item.yesterday_qty} {item.unit}</td>
                    <td className="text-right text-muted">{item.avg_qty} {item.unit}</td>
                    <td className="text-right" style={{ color: item.direction === 'up' ? 'var(--success)' : 'var(--danger)' }}>
                      {item.direction === 'up' ? '↑' : '↓'} {Math.abs(item.change_pct)}%
                    </td>
                    <td className="text-right">{item.current_stock != null ? `${item.current_stock} ${item.unit}` : '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
