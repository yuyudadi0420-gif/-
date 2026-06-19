import React from 'react'
import { Routes, Route, NavLink, useLocation, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Products from './pages/Products'
import Inventory from './pages/Inventory'
import POS from './pages/POS'
import Transactions from './pages/Transactions'
import Reports from './pages/Reports'
import Transfers from './pages/Transfers'
import Users from './pages/Users'
import AuditLogs from './pages/AuditLogs'
import Forecast from './pages/Forecast'
import Procurement from './pages/Procurement'
import Members from './pages/Members'
import Pricing from './pages/Pricing'
import Diagnosis from './pages/Diagnosis'
import NotificationBell from './components/NotificationBell'
import { useStore } from './context/StoreContext'
import { useAuth } from './context/AuthContext'

const navItems = [
  { path: '/', label: '仪表盘', icon: '📊', exact: true },
  { path: '/pos', label: '收银台', icon: '🛒' },
  { path: '/products', label: '商品管理', icon: '📦' },
  { path: '/inventory', label: '库存管理', icon: '🏬' },
  { path: '/transfers', label: '智能调拨', icon: '🚚' },
  { path: '/forecast', label: '补货预测', icon: '📈' },
  { path: '/pricing', label: '智能定价', icon: '🏷️' },
  { path: '/diagnosis', label: 'AI诊断', icon: '🤖' },
  { path: '/procurement', label: '采购管理', icon: '📦' },
  { path: '/members', label: '会员管理', icon: '👤' },
  { path: '/transactions', label: '交易记录', icon: '📋' },
  { path: '/reports', label: '数据报表', icon: '📈' },
  { path: '/users', label: '用户管理', icon: '👥', adminOnly: true },
  { path: '/audit-logs', label: '操作日志', icon: '📜', adminOnly: true },
]

const pageTitles = {
  '/': '仪表盘',
  '/pos': '收银台 · POS',
  '/products': '商品管理',
  '/inventory': '库存管理',
  '/transfers': '智能调拨',
  '/forecast': '补货预测',
  '/pricing': '智能定价',
  '/diagnosis': 'AI诊断',
  '/procurement': '采购管理',
  '/members': '会员管理',
  '/transactions': '交易记录',
  '/reports': '数据报表',
  '/users': '用户管理',
  '/audit-logs': '操作日志',
}

function StoreSwitcher() {
  const { stores, currentStoreId, currentStore, setCurrentStoreId, loading } = useStore()
  const { user } = useAuth()

  if (loading) return null

  if (user?.role === 'staff') {
    return (
      <span style={{ fontWeight: 600 }}>
        {currentStore?.store_type === 'warehouse' ? '🏭' : '🏬'} {currentStore?.name || ''}
      </span>
    )
  }

  return (
    <select
      value={currentStoreId === null ? 'all' : String(currentStoreId)}
      onChange={e => setCurrentStoreId(e.target.value === 'all' ? null : Number(e.target.value))}
      style={{ fontWeight: 600 }}
    >
      <option value="all">🌐 全部门店（总部视图）</option>
      {stores.map(s => (
        <option key={s.id} value={s.id}>
          {s.store_type === 'warehouse' ? '🏭' : '🏬'} {s.name}
        </option>
      ))}
    </select>
  )
}

export default function App() {
  const location = useLocation()
  const title = pageTitles[location.pathname] || '智慧零售'
  const { user, logout } = useAuth()
  const roleLabel = user?.role === 'admin' ? '总部管理员' : '门店员工'

  return (
    <div className="layout">
      <nav className="sidebar">
        <div className="sidebar-logo">
          <span>🏪</span>
          <div>
            <div>智慧零售</div>
            <div style={{ fontSize: 11, color: 'var(--gray-500)', fontWeight: 400 }}>全国门店智能管理平台</div>
          </div>
        </div>
        <div className="sidebar-nav">
          {navItems.filter(item => !item.adminOnly || user?.role === 'admin').map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.exact}
              className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
            >
              <span className="icon">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </div>
        <div className="sidebar-footer">v2.0.0 · 智慧零售系统</div>
      </nav>

      <div className="main">
        <div className="topbar">
          <div className="topbar-title">{title}</div>
          <div className="flex-gap text-sm text-muted">
            <StoreSwitcher />
            <span>📅 {new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'short' })}</span>
            <Link to="/screen" className="btn btn-secondary btn-sm">🖥️ 实时大屏</Link>
            <NotificationBell />
            <span>👤 {user?.full_name}（{roleLabel}）</span>
            <button className="btn btn-secondary" onClick={logout}>退出登录</button>
          </div>
        </div>
        <div className="page-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/pos" element={<POS />} />
            <Route path="/products" element={<Products />} />
            <Route path="/inventory" element={<Inventory />} />
            <Route path="/transfers" element={<Transfers />} />
            <Route path="/forecast" element={<Forecast />} />
            <Route path="/pricing" element={<Pricing />} />
            <Route path="/diagnosis" element={<Diagnosis />} />
            <Route path="/procurement" element={<Procurement />} />
            <Route path="/members" element={<Members />} />
            <Route path="/transactions" element={<Transactions />} />
            <Route path="/reports" element={<Reports />} />
            {user?.role === 'admin' && <Route path="/users" element={<Users />} />}
            {user?.role === 'admin' && <Route path="/audit-logs" element={<AuditLogs />} />}
          </Routes>
        </div>
      </div>
    </div>
  )
}
