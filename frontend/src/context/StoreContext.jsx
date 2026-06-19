import React, { createContext, useContext, useEffect, useState } from 'react'
import { storesAPI } from '../api'
import { useAuth } from './AuthContext'

const StoreContext = createContext(null)

const STORAGE_KEY = 'currentStoreId'

export function StoreProvider({ children }) {
  const { user } = useAuth()
  const isStaff = user?.role === 'staff'

  const [stores, setStores] = useState([])
  const [currentStoreId, setCurrentStoreIdState] = useState(() => {
    if (isStaff) return user.store_id
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved === 'all') return null
    if (saved) return Number(saved)
    return undefined // unset, will default once stores load
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    storesAPI.list().then(r => {
      setStores(r.data)
      if (!isStaff && currentStoreId === undefined) {
        setCurrentStoreIdState(r.data.length > 0 ? r.data[0].id : null)
      }
    }).finally(() => setLoading(false))
  }, [])

  const setCurrentStoreId = (id) => {
    if (isStaff) return
    setCurrentStoreIdState(id)
    localStorage.setItem(STORAGE_KEY, id === null ? 'all' : String(id))
  }

  const currentStore = stores.find(s => s.id === currentStoreId) || null

  return (
    <StoreContext.Provider value={{ stores, currentStoreId, currentStore, setCurrentStoreId, loading }}>
      {children}
    </StoreContext.Provider>
  )
}

export function useStore() {
  return useContext(StoreContext)
}
