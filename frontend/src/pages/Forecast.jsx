import React, { useEffect, useState } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts'
import { forecastAPI } from '../api'
import { useStore } from '../context/StoreContext'

const urgencyLabel = {
  high: { label: '紧急补货', cls: 'badge-danger' },
  medium: { label: '建议补货', cls: 'badge-warning' },
  low: { label: '正常', cls: 'badge-success' },
}

export default function Forecast() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!currentStoreId) return
    setLoading(true)
    forecastAPI.get({ store_id: currentStoreId })
      .then(r => setData(r.data))
      .finally(() => setLoading(false))
  }, [currentStoreId])

  if (storeLoading || loading) return <div className="loading">加载中...</div>

  if (!currentStoreId) {
    return (
      <div className="empty-state">
        <div className="icon">📈</div>
        <div>请先在顶部选择一个具体门店/仓库以查看补货预测</div>
      </div>
    )
  }

  if (!data) return null

  // merge history + projection for the chart
  const chartData = [
    ...data.history.map(h => ({ date: h.date.slice(5), 实际销量: h.qty, 预测销量: null })),
    ...data.projection.map(p => ({ date: p.date.slice(5), 实际销量: null, 预测销量: p.qty })),
  ]
  // bridge the line: carry last actual value into first projection point
  if (data.history.length && data.projection.length) {
    chartData[data.history.length - 1] = {
      ...chartData[data.history.length - 1],
      预测销量: chartData[data.history.length - 1].实际销量,
    }
  }

  const highCount = data.items.filter(i => i.urgency === 'high').length
  const mediumCount = data.items.filter(i => i.urgency === 'medium').length

  return (
    <div>
      <div className="text-muted text-sm mb-4">当前门店：{currentStore?.name}</div>

      <div className="stats-grid mb-4" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
        <div className="stat-card">
          <div className="stat-label">销量趋势（近14天 vs 前14天）</div>
          <div className="stat-value" style={{ color: data.trend_pct >= 0 ? 'var(--success)' : 'var(--danger)' }}>
            {data.trend_pct >= 0 ? '↑' : '↓'} {Math.abs(data.trend_pct)}%
          </div>
          <div className="stat-sub">用于预测未来7天需求</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">紧急补货商品</div>
          <div className="stat-value" style={{ color: 'var(--danger)' }}>{highCount}</div>
          <div className="stat-sub">库存可用天数 &lt; 7天</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">建议补货商品</div>
          <div className="stat-value" style={{ color: 'var(--warning)' }}>{mediumCount}</div>
          <div className="stat-sub">低于14天目标库存</div>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">
          <span className="card-title">📈 销量趋势与未来7天预测</span>
        </div>
        <div style={{ padding: '8px 16px 16px', height: 280 }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="实际销量" stroke="#4f46e5" strokeWidth={2} dot={false} connectNulls />
              <Line type="monotone" dataKey="预测销量" stroke="#d97706" strokeWidth={2} strokeDasharray="5 5" dot={false} connectNulls />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">🧠 智能补货建议</span>
        </div>
        <div className="table-wrap">
          {data.items.length === 0 ? (
            <div className="empty-state"><div className="icon">✅</div><div>暂无补货建议</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>商品</th>
                  <th>分类</th>
                  <th className="text-right">近14天日均销量</th>
                  <th className="text-right">趋势</th>
                  <th className="text-right">未来7天预测需求</th>
                  <th className="text-right">当前库存</th>
                  <th className="text-right">可用天数</th>
                  <th className="text-right">建议补货量</th>
                  <th>状态</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map(item => {
                  const u = urgencyLabel[item.urgency]
                  return (
                    <tr key={item.product_id}>
                      <td className="fw-bold">{item.product_name}</td>
                      <td className="text-muted">{item.category_name || '-'}</td>
                      <td className="text-right">{item.recent_avg_daily} {item.unit}</td>
                      <td className="text-right" style={{ color: item.trend_pct >= 0 ? 'var(--success)' : 'var(--danger)' }}>
                        {item.trend_pct >= 0 ? '↑' : '↓'} {Math.abs(item.trend_pct)}%
                      </td>
                      <td className="text-right">{item.predicted_demand_7d} {item.unit}</td>
                      <td className="text-right fw-bold">{item.current_stock} {item.unit}</td>
                      <td className="text-right">{item.days_of_stock_left != null ? `${item.days_of_stock_left} 天` : '-'}</td>
                      <td className="text-right fw-bold" style={{ color: item.suggested_restock_qty > 0 ? 'var(--primary)' : 'var(--gray-400)' }}>
                        {item.suggested_restock_qty > 0 ? `${item.suggested_restock_qty} ${item.unit}` : '-'}
                      </td>
                      <td><span className={`badge ${u.cls}`}>{u.label}</span></td>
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
