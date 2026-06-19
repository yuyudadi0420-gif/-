import React, { useEffect, useState, useCallback } from 'react'
import { inventoryAPI } from '../api'
import { useStore } from '../context/StoreContext'

function AdjustModal({ items, storeId, onSave, onClose }) {
  const [form, setForm] = useState({ product_id: '', quantity: '', movement_type: 'in', note: '' })
  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.product_id || !form.quantity) return
    const qty = form.movement_type === 'out' ? -Math.abs(Number(form.quantity)) : Math.abs(Number(form.quantity))
    await onSave({ store_id: storeId, product_id: Number(form.product_id), quantity: qty, movement_type: form.movement_type, note: form.note })
  }

  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <div className="modal-title">库存调整</div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label>选择商品 *</label>
              <select required value={form.product_id} onChange={e => set('product_id', e.target.value)}>
                <option value="">请选择商品</option>
                {items.map(item => (
                  <option key={item.product_id} value={item.product_id}>
                    {item.product?.name}（当前: {item.stock_quantity} {item.product?.unit}）
                  </option>
                ))}
              </select>
            </div>
            <div className="input-row">
              <div className="form-group">
                <label>操作类型 *</label>
                <select value={form.movement_type} onChange={e => set('movement_type', e.target.value)}>
                  <option value="in">入库</option>
                  <option value="out">出库</option>
                  <option value="adjust">盘点调整</option>
                </select>
              </div>
              <div className="form-group">
                <label>数量 *</label>
                <input required type="number" step="0.01" min="0.01" value={form.quantity} onChange={e => set('quantity', e.target.value)} placeholder="输入数量" />
              </div>
            </div>
            <div className="form-group">
              <label>备注</label>
              <textarea value={form.note} onChange={e => set('note', e.target.value)} placeholder="如: 供应商补货、损耗处理..." rows={2} />
            </div>
          </div>
          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn btn-primary">确认调整</button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function Inventory() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [items, setItems] = useState([])
  const [movements, setMovements] = useState([])
  const [alerts, setAlerts] = useState([])
  const [expiring, setExpiring] = useState([])
  const [tab, setTab] = useState('stock') // 'stock' | 'movements' | 'alerts' | 'expiring'
  const [showAdjust, setShowAdjust] = useState(false)
  const [loading, setLoading] = useState(true)

  const load = useCallback(() => {
    if (!currentStoreId) return
    setLoading(true)
    Promise.all([
      inventoryAPI.list({ store_id: currentStoreId }),
      inventoryAPI.movements({ store_id: currentStoreId, limit: 50 }),
      inventoryAPI.alerts({ store_id: currentStoreId }),
      inventoryAPI.expiring({ store_id: currentStoreId, days: 30 }),
    ]).then(([p, m, a, e]) => {
      setItems(p.data)
      setMovements(m.data)
      setAlerts(a.data)
      setExpiring(e.data)
    }).finally(() => setLoading(false))
  }, [currentStoreId])

  useEffect(() => { load() }, [load])

  const handleAdjust = async (data) => {
    try {
      await inventoryAPI.adjust(data)
      setShowAdjust(false)
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '操作失败')
    }
  }

  const typeLabel = { in: { label: '入库', cls: 'badge-success' }, out: { label: '出库', cls: 'badge-danger' }, adjust: { label: '盘点', cls: 'badge-primary' } }

  if (storeLoading) return <div className="loading">加载中...</div>

  if (!currentStoreId) {
    return (
      <div className="empty-state">
        <div className="icon">🏬</div>
        <div>请先在顶部选择一个具体门店/仓库以查看和调整库存</div>
      </div>
    )
  }

  const tabs = [
    { key: 'stock', label: `库存总览 (${items.length})` },
    { key: 'alerts', label: `预警提醒 (${alerts.length})`, warn: alerts.length > 0 },
    { key: 'expiring', label: `效期管理 (${expiring.length})`, warn: expiring.length > 0 },
    { key: 'movements', label: `变动记录` },
  ]

  return (
    <div>
      <div className="text-muted text-sm mb-4">当前门店：{currentStore?.name}</div>

      {alerts.length > 0 && (
        <div className="alert alert-warning mb-4">
          ⚠️ 有 <strong>{alerts.length}</strong> 款商品库存不足，请及时补货或查看"智能调拨"建议！
        </div>
      )}

      <div className="card">
        <div className="card-header">
          <div className="flex-gap">
            {tabs.map(t => (
              <button key={t.key} className={`btn ${tab === t.key ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => setTab(t.key)}>
                {t.warn ? '⚠️ ' : ''}{t.label}
              </button>
            ))}
          </div>
          <button className="btn btn-success" onClick={() => setShowAdjust(true)}>+ 库存调整</button>
        </div>

        {loading ? <div className="loading">加载中...</div> : (
          <div className="table-wrap">
            {tab === 'stock' && (
              <table>
                <thead>
                  <tr>
                    <th>商品名称</th>
                    <th>分类</th>
                    <th className="text-right">当前库存</th>
                    <th className="text-right">预警线</th>
                    <th className="text-right">进价</th>
                    <th className="text-right">库存价值</th>
                    <th>状态</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map(item => {
                    const p = item.product
                    const value = (p?.cost || 0) * item.stock_quantity
                    const isLow = item.stock_quantity <= item.min_stock
                    return (
                      <tr key={item.id}>
                        <td className="fw-bold">{p?.name}</td>
                        <td>{p?.category ? <span className="badge badge-primary">{p.category.name}</span> : '-'}</td>
                        <td className={`text-right fw-bold ${isLow ? 'text-warning' : ''}`}>{item.stock_quantity} {p?.unit}</td>
                        <td className="text-right text-muted">{item.min_stock} {p?.unit}</td>
                        <td className="text-right text-muted">¥{(p?.cost || 0).toFixed(2)}</td>
                        <td className="text-right">¥{value.toFixed(2)}</td>
                        <td>
                          {item.stock_quantity <= 0 ? <span className="badge badge-danger">缺货</span>
                            : isLow ? <span className="badge badge-warning">库存低</span>
                            : <span className="badge badge-success">正常</span>}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            )}

            {tab === 'alerts' && (
              alerts.length === 0 ? (
                <div className="empty-state"><div className="icon">✅</div><div>所有商品库存正常</div></div>
              ) : (
                <table>
                  <thead>
                    <tr><th>商品</th><th>分类</th><th className="text-right">当前库存</th><th className="text-right">预警线</th><th>缺口</th></tr>
                  </thead>
                  <tbody>
                    {alerts.map(item => {
                      const p = item.product
                      return (
                        <tr key={item.id}>
                          <td className="fw-bold">{p?.name}</td>
                          <td>{p?.category?.name || '-'}</td>
                          <td className="text-right text-danger fw-bold">{item.stock_quantity} {p?.unit}</td>
                          <td className="text-right text-muted">{item.min_stock} {p?.unit}</td>
                          <td><span className="badge badge-danger">缺 {Math.max(0, item.min_stock - item.stock_quantity).toFixed(0)} {p?.unit}</span></td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              )
            )}

            {tab === 'expiring' && (
              expiring.length === 0 ? (
                <div className="empty-state"><div className="icon">✅</div><div>近30天内暂无临期商品</div></div>
              ) : (
                <table>
                  <thead>
                    <tr><th>商品</th><th>分类</th><th className="text-right">当前库存</th><th>到期日期</th><th>状态</th></tr>
                  </thead>
                  <tbody>
                    {expiring.map(item => {
                      const p = item.product
                      const daysLeft = Math.ceil((new Date(item.expiry_date) - new Date()) / 86400000)
                      const expired = daysLeft < 0
                      return (
                        <tr key={item.id}>
                          <td className="fw-bold">{p?.name}</td>
                          <td>{p?.category?.name || '-'}</td>
                          <td className="text-right">{item.stock_quantity} {p?.unit}</td>
                          <td className="text-muted text-sm">{new Date(item.expiry_date).toLocaleDateString('zh-CN')}</td>
                          <td>
                            {expired
                              ? <span className="badge badge-danger">已过期</span>
                              : <span className="badge badge-warning">{daysLeft} 天后到期</span>}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              )
            )}

            {tab === 'movements' && (
              movements.length === 0 ? (
                <div className="empty-state"><div className="icon">📋</div><div>暂无变动记录</div></div>
              ) : (
                <table>
                  <thead>
                    <tr><th>商品</th><th>类型</th><th className="text-right">数量</th><th>备注</th><th>时间</th></tr>
                  </thead>
                  <tbody>
                    {movements.map(m => {
                      const t = typeLabel[m.movement_type] || { label: m.movement_type, cls: 'badge-gray' }
                      return (
                        <tr key={m.id}>
                          <td className="fw-bold">{m.product?.name || '-'}</td>
                          <td><span className={`badge ${t.cls}`}>{t.label}</span></td>
                          <td className={`text-right fw-bold ${m.quantity > 0 ? 'text-success' : 'text-danger'}`}>
                            {m.quantity > 0 ? '+' : ''}{m.quantity}
                          </td>
                          <td className="text-muted text-sm">{m.note || '-'}</td>
                          <td className="text-muted text-sm">{new Date(m.created_at).toLocaleString('zh-CN')}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              )
            )}
          </div>
        )}
      </div>

      {showAdjust && <AdjustModal items={items} storeId={currentStoreId} onSave={handleAdjust} onClose={() => setShowAdjust(false)} />}
    </div>
  )
}
