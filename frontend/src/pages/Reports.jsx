import React, { useEffect, useState } from 'react'
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { reportsAPI } from '../api'
import { useStore } from '../context/StoreContext'

const COLORS = ['#4f46e5', '#16a34a', '#d97706', '#dc2626', '#7c3aed', '#0891b2', '#db2777', '#059669']

export default function Reports() {
  const { currentStoreId, loading: storeLoading } = useStore()
  const [period, setPeriod] = useState(30)
  const [trend, setTrend] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [profit, setProfit] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (storeLoading) return
    const params = currentStoreId ? { store_id: currentStoreId } : {}
    setLoading(true)
    Promise.all([
      reportsAPI.salesTrend(period, params),
      reportsAPI.topProducts({ limit: 10, days: period, ...params }),
      reportsAPI.categoryBreakdown(period, params),
      reportsAPI.profit(period, params),
    ]).then(([t, p, c, pr]) => {
      setTrend(t.data)
      setTopProducts(p.data)
      setCategories(c.data)
      setProfit(pr.data)
    }).finally(() => setLoading(false))
  }, [period, currentStoreId, storeLoading])

  const totalSales = trend.reduce((s, d) => s + d.sales, 0)
  const totalOrders = trend.reduce((s, d) => s + d.orders, 0)
  const totalProfit = profit.reduce((s, p) => s + p.profit, 0)

  return (
    <div>
      <div className="flex-between mb-4">
        <div className="flex-gap">
          {[7, 14, 30, 90].map(d => (
            <button key={d} className={`btn btn-sm ${period === d ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setPeriod(d)}>
              近{d}天
            </button>
          ))}
        </div>
      </div>

      <div className="stats-grid mb-4" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
        <div className="stat-card">
          <div className="stat-label">周期销售额</div>
          <div className="stat-value" style={{ color: 'var(--primary)' }}>¥{totalSales.toFixed(2)}</div>
          <div className="stat-sub">近 {period} 天</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">周期订单数</div>
          <div className="stat-value">{totalOrders}</div>
          <div className="stat-sub">近 {period} 天</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">估算毛利润</div>
          <div className="stat-value" style={{ color: 'var(--success)' }}>¥{totalProfit.toFixed(2)}</div>
          <div className="stat-sub">按进价估算</div>
        </div>
      </div>

      {loading ? <div className="loading">加载中...</div> : (
        <>
          <div className="card mb-4">
            <div className="card-header"><span className="card-title">销售趋势</span></div>
            <div className="card-body" style={{ height: 280 }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trend} margin={{ top: 5, right: 30, left: 10, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} interval={period > 14 ? Math.floor(period / 10) : 0} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v, n) => [n === 'sales' ? `¥${v.toFixed(2)}` : v, n === 'sales' ? '销售额' : '订单数']} />
                  <Legend formatter={n => n === 'sales' ? '销售额(¥)' : '订单数'} />
                  <Line type="monotone" dataKey="sales" stroke="var(--primary)" strokeWidth={2} dot={false} />
                  <Line type="monotone" dataKey="orders" stroke="var(--success)" strokeWidth={2} dot={false} yAxisId={0} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="charts-grid">
            <div className="card">
              <div className="card-header"><span className="card-title">热销商品 TOP 10</span></div>
              <div className="card-body" style={{ height: 300 }}>
                {topProducts.length === 0 ? (
                  <div className="empty-state"><div className="icon">📊</div><div>暂无数据</div></div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={topProducts} layout="vertical" margin={{ top: 0, right: 20, left: 70, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                      <XAxis type="number" tick={{ fontSize: 11 }} />
                      <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={70} />
                      <Tooltip formatter={(v) => [`¥${v.toFixed(2)}`, '销售额']} />
                      <Bar dataKey="amount" fill="var(--primary)" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            <div className="card">
              <div className="card-header"><span className="card-title">分类销售占比</span></div>
              <div className="card-body" style={{ height: 300 }}>
                {categories.length === 0 ? (
                  <div className="empty-state"><div className="icon">🥧</div><div>暂无数据</div></div>
                ) : (
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={categories} dataKey="amount" nameKey="category" cx="50%" cy="50%" outerRadius={100} label={({ category, percent }) => `${category} ${(percent * 100).toFixed(1)}%`} labelLine={false}>
                        {categories.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                      </Pie>
                      <Tooltip formatter={(v) => [`¥${v.toFixed(2)}`, '销售额']} />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>
          </div>

          <div className="card mt-4">
            <div className="card-header"><span className="card-title">利润分析（按商品）</span></div>
            <div className="table-wrap">
              {profit.length === 0 ? (
                <div className="empty-state"><div className="icon">💹</div><div>暂无利润数据</div></div>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>商品名称</th>
                      <th className="text-right">销售额</th>
                      <th className="text-right">成本</th>
                      <th className="text-right">毛利润</th>
                      <th className="text-right">毛利率</th>
                    </tr>
                  </thead>
                  <tbody>
                    {profit.map((p, i) => (
                      <tr key={i}>
                        <td className="fw-bold">{p.name}</td>
                        <td className="text-right">¥{p.revenue.toFixed(2)}</td>
                        <td className="text-right text-muted">¥{p.cost.toFixed(2)}</td>
                        <td className={`text-right fw-bold ${p.profit >= 0 ? 'text-success' : 'text-danger'}`}>
                          {p.profit >= 0 ? '+' : ''}¥{p.profit.toFixed(2)}
                        </td>
                        <td className="text-right">
                          <span className={`badge ${p.margin >= 20 ? 'badge-success' : p.margin >= 10 ? 'badge-warning' : 'badge-danger'}`}>
                            {p.margin}%
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
