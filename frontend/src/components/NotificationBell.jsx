import React, { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { notificationsAPI } from '../api'

const levelIcon = { danger: '🔴', warning: '🟡', info: '🔵' }

export default function NotificationBell() {
  const [items, setItems] = useState([])
  const [open, setOpen] = useState(false)
  const ref = useRef(null)
  const navigate = useNavigate()

  useEffect(() => {
    const load = () => notificationsAPI.list().then(r => setItems(r.data)).catch(() => {})
    load()
    const timer = setInterval(load, 30000)
    return () => clearInterval(timer)
  }, [])

  useEffect(() => {
    const onClickOutside = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', onClickOutside)
    return () => document.removeEventListener('mousedown', onClickOutside)
  }, [])

  const handleClick = (item) => {
    setOpen(false)
    if (item.link) navigate(item.link)
  }

  return (
    <div style={{ position: 'relative' }} ref={ref}>
      <button className="btn btn-secondary" onClick={() => setOpen(o => !o)} style={{ position: 'relative' }}>
        🔔
        {items.length > 0 && (
          <span style={{
            position: 'absolute', top: -4, right: -4, background: 'var(--danger)', color: 'white',
            borderRadius: '100px', fontSize: 10, fontWeight: 700, minWidth: 16, height: 16,
            display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 4px',
          }}>
            {items.length > 99 ? '99+' : items.length}
          </span>
        )}
      </button>
      {open && (
        <div style={{
          position: 'absolute', right: 0, top: '110%', width: 360, maxHeight: 420, overflowY: 'auto',
          background: 'white', border: '1px solid var(--gray-200)', borderRadius: 'var(--radius)',
          boxShadow: 'var(--shadow-md)', zIndex: 200,
        }}>
          <div style={{ padding: '10px 16px', borderBottom: '1px solid var(--gray-100)', fontWeight: 600, fontSize: 13 }}>
            通知中心 {items.length > 0 && `(${items.length})`}
          </div>
          {items.length === 0 ? (
            <div className="text-sm text-muted" style={{ padding: 24, textAlign: 'center' }}>暂无通知</div>
          ) : (
            items.map((item, idx) => (
              <div
                key={idx}
                onClick={() => handleClick(item)}
                style={{ padding: '10px 16px', borderBottom: '1px solid var(--gray-100)', cursor: 'pointer', display: 'flex', gap: 8 }}
                onMouseEnter={e => e.currentTarget.style.background = 'var(--gray-50)'}
                onMouseLeave={e => e.currentTarget.style.background = 'white'}
              >
                <span>{levelIcon[item.level] || '🔵'}</span>
                <div>
                  <div className="fw-bold text-sm">{item.title}</div>
                  <div className="text-sm text-muted">{item.message}</div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}
