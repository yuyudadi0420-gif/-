import React, { useEffect, useState } from 'react'
import { inventoryAPI, membersAPI, transactionsAPI } from '../api'
import { useStore } from '../context/StoreContext'

function loadStoreProducts(storeId) {
  return inventoryAPI.list({ store_id: storeId }).then(r => r.data.map(item => ({
    id: item.product_id,
    name: item.product?.name,
    price: item.product?.price,
    unit: item.product?.unit,
    category: item.product?.category,
    stock_quantity: item.stock_quantity,
    min_stock: item.min_stock,
  })))
}

export default function POS() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [products, setProducts] = useState([])
  const [search, setSearch] = useState('')
  const [cart, setCart] = useState([])
  const [discount, setDiscount] = useState(0)
  const [payMethod, setPayMethod] = useState('现金')
  const [cashier, setCashier] = useState('收银员')
  const [processing, setProcessing] = useState(false)
  const [lastReceipt, setLastReceipt] = useState(null)
  const [memberPhone, setMemberPhone] = useState('')
  const [member, setMember] = useState(null)
  const [memberLookupError, setMemberLookupError] = useState('')
  const [memberLookupLoading, setMemberLookupLoading] = useState(false)

  useEffect(() => {
    if (!currentStoreId) return
    loadStoreProducts(currentStoreId).then(setProducts)
    setCart([])
  }, [currentStoreId])

  const filtered = search
    ? products.filter(p => p.name.includes(search) || (p.barcode || '').includes(search))
    : products

  const addToCart = (product) => {
    setCart(prev => {
      const existing = prev.find(i => i.product_id === product.id)
      if (existing) {
        return prev.map(i => i.product_id === product.id ? { ...i, qty: i.qty + 1 } : i)
      }
      return [...prev, { product_id: product.id, name: product.name, price: product.price, qty: 1, unit: product.unit }]
    })
  }

  const updateQty = (pid, delta) => {
    setCart(prev => {
      const next = prev.map(i => i.product_id === pid ? { ...i, qty: Math.max(0, i.qty + delta) } : i)
      return next.filter(i => i.qty > 0)
    })
  }

  const removeItem = (pid) => setCart(prev => prev.filter(i => i.product_id !== pid))

  const handleMemberLookup = async () => {
    const phone = memberPhone.trim()
    if (!phone) return
    setMemberLookupLoading(true)
    setMemberLookupError('')
    try {
      const res = await membersAPI.list({ search: phone })
      const found = res.data.find(m => m.phone === phone)
      if (found) {
        setMember(found)
      } else {
        const created = await membersAPI.create({ phone, name: '' })
        setMember(created.data)
      }
    } catch (err) {
      setMemberLookupError(err.response?.data?.detail || '查询/注册会员失败')
    } finally {
      setMemberLookupLoading(false)
    }
  }

  const clearMember = () => {
    setMember(null)
    setMemberPhone('')
    setMemberLookupError('')
  }

  const subtotal = cart.reduce((s, i) => s + i.qty * i.price, 0)
  const total = Math.max(0, subtotal - (Number(discount) || 0))

  const handleCheckout = async () => {
    if (cart.length === 0) { alert('购物车为空'); return }
    setProcessing(true)
    try {
      const payload = {
        store_id: currentStoreId,
        member_id: member?.id || null,
        discount_amount: Number(discount) || 0,
        payment_method: payMethod,
        cashier,
        items: cart.map(i => ({ product_id: i.product_id, product_name: i.name, quantity: i.qty, unit_price: i.price })),
      }
      const res = await transactionsAPI.create(payload)
      setLastReceipt(res.data)
      setCart([])
      setDiscount(0)
      setSearch('')
      clearMember()
      // refresh product list to get updated stock
      loadStoreProducts(currentStoreId).then(setProducts)
    } catch (err) {
      alert(err.response?.data?.detail || '结账失败')
    } finally {
      setProcessing(false)
    }
  }

  if (storeLoading) return <div className="loading">加载中...</div>

  if (!currentStoreId) {
    return (
      <div className="empty-state">
        <div className="icon">🛒</div>
        <div>请先在顶部选择一个具体门店以使用收银台</div>
      </div>
    )
  }

  return (
    <div>
      <div className="text-muted text-sm mb-4">当前门店：{currentStore?.name}</div>
      {lastReceipt && (
        <div className="alert alert-success mb-4 flex-between">
          <span>
            ✅ 交易成功！单号: <strong>{lastReceipt.transaction_no}</strong>，实收 <strong>¥{lastReceipt.total_amount.toFixed(2)}</strong>
            {lastReceipt.points_earned > 0 && <> · 会员获得 <strong>{lastReceipt.points_earned}</strong> 积分</>}
          </span>
          <button className="btn btn-secondary btn-sm" onClick={() => setLastReceipt(null)}>关闭</button>
        </div>
      )}

      <div className="pos-layout">
        {/* Product List */}
        <div>
          <div className="card mb-4" style={{ padding: '12px 16px' }}>
            <input
              value={search} onChange={e => setSearch(e.target.value)}
              placeholder="搜索商品名称或扫条码..."
              style={{ border: '2px solid var(--primary)', fontSize: 16 }}
            />
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))', gap: 12 }}>
            {filtered.map(p => (
              <div key={p.id}
                className="card"
                style={{ padding: 14, cursor: p.stock_quantity <= 0 ? 'not-allowed' : 'pointer', opacity: p.stock_quantity <= 0 ? 0.5 : 1 }}
                onClick={() => p.stock_quantity > 0 && addToCart(p)}
              >
                <div style={{ fontSize: 28, marginBottom: 6, textAlign: 'center' }}>
                  {p.category?.name === '饮料' ? '🥤' : p.category?.name === '零食' ? '🍿' : p.category?.name === '日用品' ? '🧴' : p.category?.name === '乳制品' ? '🥛' : '📦'}
                </div>
                <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 4, lineHeight: 1.3 }}>{p.name}</div>
                <div style={{ color: 'var(--primary)', fontWeight: 700 }}>¥{p.price.toFixed(2)}</div>
                <div className="text-sm text-muted">库存: {p.stock_quantity} {p.unit}</div>
                {p.stock_quantity <= p.min_stock && p.stock_quantity > 0 && (
                  <div className="text-sm text-warning">⚠️ 库存低</div>
                )}
                {p.stock_quantity <= 0 && <div className="text-sm text-danger">缺货</div>}
              </div>
            ))}
            {filtered.length === 0 && <div style={{ gridColumn: '1/-1', textAlign: 'center', padding: 40, color: 'var(--gray-400)' }}>未找到商品</div>}
          </div>
        </div>

        {/* Cart */}
        <div className="pos-cart">
          <div className="card mb-4">
            <div className="card-header">
              <span className="card-title">👤 会员</span>
            </div>
            <div style={{ padding: '12px 16px' }}>
              {member ? (
                <div className="flex-between">
                  <div>
                    <div className="fw-bold">{member.name || '会员'} · {member.phone}</div>
                    <div className="text-sm text-muted">当前积分: {member.points}</div>
                  </div>
                  <button className="btn btn-secondary btn-sm" onClick={clearMember}>移除</button>
                </div>
              ) : (
                <div className="flex-gap">
                  <input
                    value={memberPhone}
                    onChange={e => setMemberPhone(e.target.value)}
                    placeholder="输入会员手机号"
                    style={{ flex: 1 }}
                  />
                  <button className="btn btn-primary btn-sm" onClick={handleMemberLookup} disabled={memberLookupLoading || !memberPhone.trim()}>
                    {memberLookupLoading ? '查询中...' : '查询/注册'}
                  </button>
                </div>
              )}
              {memberLookupError && <div className="text-sm text-danger" style={{ marginTop: 6 }}>{memberLookupError}</div>}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <span className="card-title">🛒 购物车</span>
              {cart.length > 0 && <button className="btn btn-secondary btn-sm" onClick={() => setCart([])}>清空</button>}
            </div>
            <div style={{ padding: '0 16px', minHeight: 120 }}>
              {cart.length === 0 ? (
                <div className="empty-state" style={{ padding: '30px 0' }}>
                  <div className="icon">🛒</div>
                  <div>点击商品加入购物车</div>
                </div>
              ) : (
                cart.map(item => (
                  <div key={item.product_id} className="cart-item">
                    <div className="cart-item-name">{item.name}</div>
                    <div style={{ fontSize: 13, color: 'var(--primary)', minWidth: 60, textAlign: 'right' }}>¥{(item.qty * item.price).toFixed(2)}</div>
                    <div className="qty-ctrl">
                      <button className="qty-btn" onClick={() => updateQty(item.product_id, -1)}>−</button>
                      <span className="qty-val">{item.qty}</span>
                      <button className="qty-btn" onClick={() => updateQty(item.product_id, 1)}>+</button>
                    </div>
                    <button style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--gray-400)', fontSize: 16 }} onClick={() => removeItem(item.product_id)}>✕</button>
                  </div>
                ))
              )}
            </div>

            <div style={{ padding: '12px 16px', borderTop: '1px solid var(--gray-100)' }}>
              <div className="flex-between mb-4">
                <span className="text-muted">小计</span>
                <span className="fw-bold">¥{subtotal.toFixed(2)}</span>
              </div>
              <div className="flex-between mb-4">
                <span className="text-muted">优惠金额 (¥)</span>
                <input type="number" min="0" step="0.01" value={discount}
                  onChange={e => setDiscount(e.target.value)}
                  style={{ width: 90, textAlign: 'right', padding: '4px 8px' }}
                />
              </div>
              <div className="flex-between" style={{ fontSize: 18, fontWeight: 700, marginBottom: 12 }}>
                <span>实收</span>
                <span style={{ color: 'var(--primary)' }}>¥{total.toFixed(2)}</span>
              </div>

              <div className="form-group">
                <label>支付方式</label>
                <select value={payMethod} onChange={e => setPayMethod(e.target.value)}>
                  {['现金', '微信', '支付宝', '银行卡'].map(m => <option key={m}>{m}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>收银员</label>
                <input value={cashier} onChange={e => setCashier(e.target.value)} />
              </div>

              <button className="btn btn-primary w-full" style={{ fontSize: 16, padding: '12px', justifyContent: 'center' }}
                onClick={handleCheckout} disabled={processing || cart.length === 0}>
                {processing ? '处理中...' : '💳 结账'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
