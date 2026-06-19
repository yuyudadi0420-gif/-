import React, { useEffect, useState, useCallback } from 'react'
import { procurementAPI, productsAPI } from '../api'
import { useStore } from '../context/StoreContext'
import { useAuth } from '../context/AuthContext'

const statusLabel = {
  draft: { label: '草稿', cls: 'badge-gray' },
  ordered: { label: '已下单·待入库', cls: 'badge-warning' },
  received: { label: '已入库', cls: 'badge-success' },
  cancelled: { label: '已取消', cls: 'badge-danger' },
}

function PurchaseOrderModal({ suppliers, products, defaultStoreId, stores, isAdmin, onSave, onClose }) {
  const [supplierId, setSupplierId] = useState(suppliers[0]?.id ?? '')
  const [storeId, setStoreId] = useState(defaultStoreId ?? '')
  const [note, setNote] = useState('')
  const [items, setItems] = useState([{ product_id: '', quantity: '', unit_cost: '' }])
  const [saving, setSaving] = useState(false)

  const setItem = (idx, k, v) => {
    setItems(list => list.map((it, i) => i === idx ? { ...it, [k]: v } : it))
  }
  const addItem = () => setItems(list => [...list, { product_id: '', quantity: '', unit_cost: '' }])
  const removeItem = (idx) => setItems(list => list.filter((_, i) => i !== idx))

  const handleSubmit = async (e) => {
    e.preventDefault()
    const cleanItems = items
      .filter(it => it.product_id && it.quantity)
      .map(it => ({ product_id: Number(it.product_id), quantity: Number(it.quantity), unit_cost: it.unit_cost === '' ? 0 : Number(it.unit_cost) }))
    if (!cleanItems.length) {
      alert('请至少添加一项商品')
      return
    }
    setSaving(true)
    try {
      await onSave({ supplier_id: Number(supplierId), store_id: Number(storeId), note, items: cleanItems })
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay">
      <div className="modal" style={{ maxWidth: 640 }}>
        <div className="modal-header">
          <div className="modal-title">新建采购单</div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="input-row">
              <div className="form-group">
                <label>供应商 *</label>
                <select required value={supplierId} onChange={e => setSupplierId(e.target.value)}>
                  {suppliers.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>入库门店 *</label>
                {isAdmin ? (
                  <select required value={storeId} onChange={e => setStoreId(e.target.value)}>
                    <option value="">请选择</option>
                    {stores.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                  </select>
                ) : (
                  <input disabled value={stores.find(s => s.id === defaultStoreId)?.name || ''} />
                )}
              </div>
            </div>

            <div className="form-group">
              <label>采购明细 *</label>
              {items.map((it, idx) => (
                <div className="input-row" key={idx} style={{ marginBottom: 8 }}>
                  <select style={{ flex: 2 }} value={it.product_id} onChange={e => setItem(idx, 'product_id', e.target.value)}>
                    <option value="">选择商品</option>
                    {products.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
                  </select>
                  <input style={{ flex: 1 }} type="number" min="0" step="0.1" placeholder="数量" value={it.quantity} onChange={e => setItem(idx, 'quantity', e.target.value)} />
                  <input style={{ flex: 1 }} type="number" min="0" step="0.01" placeholder="进价(¥)" value={it.unit_cost} onChange={e => setItem(idx, 'unit_cost', e.target.value)} />
                  <button type="button" className="btn btn-secondary btn-sm" onClick={() => removeItem(idx)} disabled={items.length === 1}>✕</button>
                </div>
              ))}
              <button type="button" className="btn btn-secondary btn-sm" onClick={addItem}>+ 添加一项</button>
            </div>

            <div className="form-group">
              <label>备注</label>
              <textarea value={note} onChange={e => setNote(e.target.value)} rows={2} />
            </div>
          </div>
          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn btn-primary" disabled={saving}>{saving ? '提交中...' : '保存'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function Procurement() {
  const { stores, currentStoreId } = useStore()
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin'
  const [orders, setOrders] = useState([])
  const [suppliers, setSuppliers] = useState([])
  const [products, setProducts] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)

  const filterStoreId = isAdmin ? currentStoreId : user?.store_id

  const load = useCallback(() => {
    setLoading(true)
    const params = {}
    if (filterStoreId) params.store_id = filterStoreId
    if (statusFilter) params.status = statusFilter
    Promise.all([
      procurementAPI.list(params),
      procurementAPI.suppliers(),
      productsAPI.list({ is_active: true }),
    ]).then(([o, s, p]) => {
      setOrders(o.data)
      setSuppliers(s.data)
      setProducts(p.data)
    }).finally(() => setLoading(false))
  }, [filterStoreId, statusFilter])

  useEffect(() => { load() }, [load])

  const handleCreate = async (data) => {
    try {
      await procurementAPI.create(data)
      setShowModal(false)
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '创建采购单失败')
    }
  }

  const handleStatusChange = async (order, status) => {
    if (status === 'received' && !confirm(`确认采购单 ${order.order_no} 已到货？这将增加门店库存。`)) return
    try {
      await procurementAPI.updateStatus(order.id, status)
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '操作失败')
    }
  }

  const orderTotal = (order) => order.items.reduce((sum, it) => sum + it.quantity * it.unit_cost, 0)

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <span className="card-title">📦 采购单管理</span>
          <div className="flex-gap">
            {['', 'draft', 'ordered', 'received', 'cancelled'].map(s => (
              <button key={s} className={`btn btn-sm ${statusFilter === s ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setStatusFilter(s)}>
                {s === '' ? '全部' : statusLabel[s].label}
              </button>
            ))}
            <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ 新建采购单</button>
          </div>
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : orders.length === 0 ? (
            <div className="empty-state"><div className="icon">📦</div><div>暂无采购单</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>采购单号</th>
                  <th>供应商</th>
                  <th>入库门店</th>
                  <th>商品明细</th>
                  <th className="text-right">总金额</th>
                  <th>状态</th>
                  <th>创建时间</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {orders.map(o => {
                  const s = statusLabel[o.status] || { label: o.status, cls: 'badge-gray' }
                  const canManage = isAdmin || user?.store_id === o.store_id
                  return (
                    <tr key={o.id}>
                      <td className="fw-bold">{o.order_no}</td>
                      <td>{o.supplier?.name}</td>
                      <td>{o.store?.name}</td>
                      <td className="text-sm text-muted">
                        {o.items.map(it => `${it.product?.name} x${it.quantity}`).join('、')}
                      </td>
                      <td className="text-right">¥{orderTotal(o).toFixed(2)}</td>
                      <td><span className={`badge ${s.cls}`}>{s.label}</span></td>
                      <td className="text-sm text-muted">{new Date(o.created_at).toLocaleString('zh-CN')}</td>
                      <td>
                        {canManage && o.status === 'draft' && (
                          <div className="flex-gap">
                            <button className="btn btn-primary btn-sm" onClick={() => handleStatusChange(o, 'ordered')}>下单</button>
                            <button className="btn btn-danger btn-sm" onClick={() => handleStatusChange(o, 'cancelled')}>取消</button>
                          </div>
                        )}
                        {canManage && o.status === 'ordered' && (
                          <div className="flex-gap">
                            <button className="btn btn-success btn-sm" onClick={() => handleStatusChange(o, 'received')}>确认入库</button>
                            <button className="btn btn-danger btn-sm" onClick={() => handleStatusChange(o, 'cancelled')}>取消</button>
                          </div>
                        )}
                        {(!canManage || o.status === 'received' || o.status === 'cancelled') && '-'}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {showModal && (
        <PurchaseOrderModal
          suppliers={suppliers}
          products={products}
          stores={stores}
          isAdmin={isAdmin}
          defaultStoreId={isAdmin ? currentStoreId : user?.store_id}
          onSave={handleCreate}
          onClose={() => setShowModal(false)}
        />
      )}
    </div>
  )
}
