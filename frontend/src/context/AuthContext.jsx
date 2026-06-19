import React, { createContext, useContext, useEffect, useState } from 'react'
import { authAPI, setAuthToken, setUnauthorizedHandler } from '../api'

const AuthContext = createContext(null)
const TOKEN_KEY = 'authToken'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const logout = () => {
    localStorage.removeItem(TOKEN_KEY)
    setAuthToken(null)
    setUser(null)
  }

  useEffect(() => {
    setUnauthorizedHandler(logout)
    const token = localStorage.getItem(TOKEN_KEY)
    if (!token) {
      setLoading(false)
      return
    }
    setAuthToken(token)
    authAPI.me()
      .then(r => setUser(r.data))
      .catch(() => logout())
      .finally(() => setLoading(false))
  }, [])

  const login = async (username, password) => {
    const r = await authAPI.login(username, password)
    localStorage.setItem(TOKEN_KEY, r.data.access_token)
    setAuthToken(r.data.access_token)
    setUser(r.data.user)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
