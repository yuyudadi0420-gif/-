import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { reportsAPI } from '../api'
import { useStore } from '../context/StoreContext'

function StatCard({ label, value, sub, icon, color = 'var(--primary)' }) {
  return (
    <div className="stat-card">
      <div className="flex-between mb-4">
        <div className="stat-label">{label}</div>
        <div className="stat-icon">{icon}</div>
      </div>
      <div className="stat-value" style={{ color }}>{value}</div>
      {sub && <div className="stat-sub">{sub}</div>}
    </div>
  )
}

export default function Dashboard() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [stats, setStats] = useState(null)
  const [trend, setTrend] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (storeLoading) return
    const params = currentStoreId ? { store_id: currentStoreId } : {}
    setLoading(true)
    Promise.all([
      reportsAPI.dashboard(params),
      reportsAPI.salesTrend(7, params),
      reportsAPI.topProducts({ limit: 5, ...params }),
    ]).then(([s, t, p]) => {
      setStats(s.data)
      setTrend(t.data)
      setTopProducts(p.data)
    }).finally(() => setLoading(false))
  }, [currentStoreId, storeLoading])

  if (loading || storeLoading) return <div className="loading">加载中...</div>

  const fmt = (n) => `¥${Number(n || 0).toFixed(2)}`

  return (
    <div>
      <div className="text-muted text-sm mb-4">
        当前视角：{currentStoreId ? `${currentStore?.name || ''}` : '全部门店（总部汇总）'}
      </div>
      <div className="stats-grid">
        <StatCard label="今日销售额" value={fmt(stats?.today_sales)} sub={`共 ${stats?.today_orders} 笔订单`} icon="💰" color="var(--primary)" />
        <StatCard label="本月销售额" value={fmt(stats?.month_sales)} sub={`共 ${stats?.month_orders} 笔订单`} icon="📅" color="var(--success)" />
        <StatCard label="在售商品数" value={stats?.total_products} sub={stats?.low_stock_count > 0 ? `⚠️ ${stats.low_stock_count} 款库存不足` : '库存状态正常'} icon="📦" color={stats?.low_stock_count > 0 ? 'var(--warning)' : 'var(--gray-800)'} />
        <StatCard label="库存总价值" value={fmt(stats?.inventory_value)} sub="按进价计算" icon="🏬" color="var(--gray-800)" />
      </div>

      {stats?.low_stock_count > 0 && (
        <div className="alert alert-warning mb-4">
          ⚠️ 当前有 <strong>{stats.low_stock_count}</strong> 款商品库存低于预警线，请及时补货。
          <Link to="/inventory" style={{ marginLeft: 8, color: 'var(--warning)', fontWeight: 600 }}>查看详情 →</Link>
        </div>
      )}

      <div className="charts-grid">
        <div className="card">
          <div className="card-header">
            <span className="card-title">近7天销售趋势</span>
          </div>
          <div className="card-body" style={{ height: 260 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trend} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v) => [`¥${v.toFixed(2)}`, '销售额']} />
                <Line type="monotone" dataKey="sales" stroke="var(--primary)" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title">热销商品 TOP 5</span>
          </div>
          <div className="card-body" style={{ height: 260 }}>
            {topProducts.length === 0 ? (
              <div className="empty-state"><div className="icon">📊</div><div>暂无销售数据</div></div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topProducts} layout="vertical" margin={{ top: 0, right: 20, left: 60, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={60} />
                  <Tooltip formatter={(v) => [`¥${v.toFixed(2)}`, '销售额']} />
                  <Bar dataKey="amount" fill="var(--primary)" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      <div className="card mt-4">
        <div className="card-header">
          <span className="card-title">今日订单概览</span>
          <Link to="/transactions" className="btn btn-secondary btn-sm">查看全部</Link>
        </div>
        <div className="card-body">
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16, textAlign: 'center' }}>
            <div>
              <div style={{ fontSize: 24, fontWeight: 700, color: 'var(--primary)' }}>{stats?.today_orders}</div>
              <div className="text-muted text-sm">今日订单数</div>
            </div>
            <div>
              <div style={{ fontSize: 24, fontWeight: 700, color: 'var(--success)' }}>{fmt(stats?.today_sales)}</div>
              <div className="text-muted text-sm">今日营业额</div>
            </div>
            <div>
              <div style={{ fontSize: 24, fontWeight: 700, color: 'var(--gray-800)' }}>
                {stats?.today_orders ? fmt(stats.today_sales / stats.today_orders) : '¥0.00'}
              </div>
              <div className="text-muted text-sm">客单价</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
