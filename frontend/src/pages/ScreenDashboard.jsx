import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { reportsAPI } from '../api'
import { useStore } from '../context/StoreContext'
import { useAuth } from '../context/AuthContext'

const REFRESH_INTERVAL = 30000

export default function ScreenDashboard() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { stores, currentStoreId, currentStore, setCurrentStoreId, loading: storeLoading } = useStore()
  const [now, setNow] = useState(new Date())
  const [stats, setStats] = useState(null)
  const [trend, setTrend] = useState([])
  const [topProducts, setTopProducts] = useState([])

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  useEffect(() => {
    if (storeLoading) return
    const params = currentStoreId ? { store_id: currentStoreId } : {}
    const load = () => {
      Promise.all([
        reportsAPI.dashboard(params),
        reportsAPI.salesTrend(7, params),
        reportsAPI.topProducts({ limit: 5, ...params }),
      ]).then(([s, t, p]) => {
        setStats(s.data)
        setTrend(t.data)
        setTopProducts(p.data)
      })
    }
    load()
    const t = setInterval(load, REFRESH_INTERVAL)
    return () => clearInterval(t)
  }, [currentStoreId, storeLoading])

  const fmt = (n) => `¥${Number(n || 0).toFixed(2)}`

  return (
    <div className="screen-dashboard">
      <div className="screen-header">
        <div>
          <div className="screen-title">🏪 智慧零售 · 实时数据大屏</div>
          <div className="sub">
            {user?.role === 'admin' ? (
              <select
                value={currentStoreId === null ? 'all' : String(currentStoreId)}
                onChange={e => setCurrentStoreId(e.target.value === 'all' ? null : Number(e.target.value))}
                style={{ background: 'transparent', color: '#8b9bc4', border: '1px solid rgba(255,255,255,0.15)', borderRadius: 6, padding: '2px 8px' }}
              >
                <option value="all">🌐 全部门店（总部视图）</option>
                {stores.map(s => (
                  <option key={s.id} value={s.id}>{s.store_type === 'warehouse' ? '🏭' : '🏬'} {s.name}</option>
                ))}
              </select>
            ) : (
              <span>{currentStore?.store_type === 'warehouse' ? '🏭' : '🏬'} {currentStore?.name || ''}</span>
            )}
          </div>
        </div>
        <div className="screen-clock">
          <div>{now.toLocaleTimeString('zh-CN')}</div>
          <div className="date">{now.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })}</div>
        </div>
        <button className="screen-exit" onClick={() => navigate('/')}>退出大屏 ✕</button>
      </div>

      <div className="screen-stats">
        <div className="screen-card">
          <div className="label">💰 今日销售额</div>
          <div className="value">{fmt(stats?.today_sales)}</div>
        </div>
        <div className="screen-card">
          <div className="label">📋 今日订单数</div>
          <div className="value">{stats?.today_orders ?? 0}<span className="unit">单</span></div>
        </div>
        <div className="screen-card">
          <div className="label">⚠️ 库存不足品项</div>
          <div className="value" style={{ color: stats?.low_stock_count > 0 ? '#fca5a5' : '#fff' }}>
            {stats?.low_stock_count ?? 0}<span className="unit">款</span>
          </div>
        </div>
        <div className="screen-card">
          <div className="label">🏬 库存总价值</div>
          <div className="value">{fmt(stats?.inventory_value)}</div>
        </div>
      </div>

      <div className="screen-grid">
        <div className="screen-panel">
          <div className="screen-panel-title">📈 近7天销售趋势</div>
          <div style={{ height: 280 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trend} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                <XAxis dataKey="date" tick={{ fontSize: 12, fill: '#8b9bc4' }} />
                <YAxis tick={{ fontSize: 12, fill: '#8b9bc4' }} />
                <Tooltip formatter={(v) => [`¥${v.toFixed(2)}`, '销售额']} contentStyle={{ background: '#1a2a4a', border: 'none', borderRadius: 8, color: '#fff' }} />
                <Line type="monotone" dataKey="sales" stroke="#818cf8" strokeWidth={3} dot={{ r: 4, fill: '#818cf8' }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="screen-panel">
          <div className="screen-panel-title">🔥 热销商品 TOP 5</div>
          {topProducts.length === 0 ? (
            <div style={{ color: '#8b9bc4', textAlign: 'center', padding: '40px 0' }}>暂无销售数据</div>
          ) : (
            topProducts.map((p, i) => (
              <div className="screen-list-item" key={p.name}>
                <span><span className="screen-badge">{i + 1}</span> {p.name}</span>
                <span>{fmt(p.amount)}</span>
              </div>
            ))
          )}
        </div>
      </div>

      <div className="screen-grid" style={{ marginTop: 16 }}>
        <div className="screen-panel">
          <div className="screen-panel-title">📅 本月概览</div>
          <div className="screen-list-item">
            <span>本月销售额</span>
            <span style={{ fontWeight: 700 }}>{fmt(stats?.month_sales)}</span>
          </div>
          <div className="screen-list-item">
            <span>本月订单数</span>
            <span style={{ fontWeight: 700 }}>{stats?.month_orders ?? 0} 单</span>
          </div>
          <div className="screen-list-item">
            <span>在售商品数</span>
            <span style={{ fontWeight: 700 }}>{stats?.total_products ?? 0} 款</span>
          </div>
        </div>
        <div className="screen-panel">
          <div className="screen-panel-title">📊 客单价</div>
          <div style={{ textAlign: 'center', padding: '24px 0' }}>
            <div style={{ fontSize: 40, fontWeight: 700, color: '#a5b4fc' }}>
              {stats?.today_orders ? fmt(stats.today_sales / stats.today_orders) : '¥0.00'}
            </div>
            <div style={{ color: '#8b9bc4', marginTop: 8 }}>今日平均客单价</div>
          </div>
        </div>
      </div>
    </div>
  )
}
