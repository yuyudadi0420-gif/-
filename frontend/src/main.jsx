import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import App from './App'
import Login from './pages/Login'
import ScreenDashboard from './pages/ScreenDashboard'
import { AuthProvider, useAuth } from './context/AuthContext'
import { StoreProvider } from './context/StoreContext'
import './index.css'

function Root() {
  const { user, loading } = useAuth()

  if (loading) return <div className="loading">加载中...</div>
  if (!user) return <Login />

  return (
    <StoreProvider>
      <Routes>
        <Route path="/screen" element={<ScreenDashboard />} />
        <Route path="/*" element={<App />} />
      </Routes>
    </StoreProvider>
  )
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <AuthProvider>
      <Root />
    </AuthProvider>
  </BrowserRouter>
)
