import React, { useEffect, useState, useCallback } from 'react'
import { productsAPI, categoriesAPI } from '../api'
import { useAuth } from '../context/AuthContext'

function ProductModal({ product, categories, onSave, onClose }) {
  const [form, setForm] = useState({
    name: '', barcode: '', category_id: '', price: '', cost: '', unit: '个',
    description: '', is_active: true,
    ...product,
    category_id: product?.category_id ?? '',
  })

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))
  const num = (v) => v === '' ? null : Number(v)

  const handleSubmit = async (e) => {
    e.preventDefault()
    const data = {
      ...form,
      category_id: form.category_id === '' ? null : Number(form.category_id),
      price: Number(form.price),
      cost: num(form.cost) ?? 0,
      barcode: form.barcode || null,
      shelf_life_days: form.shelf_life_days === '' || form.shelf_life_days == null ? null : Number(form.shelf_life_days),
    }
    await onSave(data)
  }

  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <div className="modal-title">{product ? '编辑商品' : '新增商品'}</div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label>商品名称 *</label>
              <input required value={form.name} onChange={e => set('name', e.target.value)} placeholder="输入商品名称" />
            </div>
            <div className="input-row">
              <div className="form-group">
                <label>条形码</label>
                <input value={form.barcode || ''} onChange={e => set('barcode', e.target.value)} placeholder="选填" />
              </div>
              <div className="form-group">
                <label>分类</label>
                <select value={form.category_id} onChange={e => set('category_id', e.target.value)}>
                  <option value="">未分类</option>
                  {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
            </div>
            <div className="input-row">
              <div className="form-group">
                <label>售价 (¥) *</label>
                <input required type="number" step="0.01" min="0" value={form.price} onChange={e => set('price', e.target.value)} placeholder="0.00" />
              </div>
              <div className="form-group">
                <label>进价 (¥)</label>
                <input type="number" step="0.01" min="0" value={form.cost} onChange={e => set('cost', e.target.value)} placeholder="0.00" />
              </div>
            </div>
            <div className="input-row">
              <div className="form-group">
                <label>单位</label>
                <input value={form.unit} onChange={e => set('unit', e.target.value)} placeholder="个/瓶/kg..." />
              </div>
              <div className="form-group">
                <label>状态</label>
                <select value={form.is_active} onChange={e => set('is_active', e.target.value === 'true')}>
                  <option value="true">上架</option>
                  <option value="false">下架</option>
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>保质期 (天)</label>
              <input type="number" min="0" value={form.shelf_life_days ?? ''} onChange={e => set('shelf_life_days', e.target.value)} placeholder="留空表示不跟踪效期" />
            </div>
            <div className="form-group">
              <label>备注</label>
              <textarea value={form.description} onChange={e => set('description', e.target.value)} rows={2} />
            </div>
          </div>
          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>取消</button>
            <button type="submit" className="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function Products() {
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin'
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [search, setSearch] = useState('')
  const [catFilter, setCatFilter] = useState('')
  const [modal, setModal] = useState(null) // null | 'new' | product object
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    const params = { active_only: false }
    if (search) params.search = search
    if (catFilter) params.category_id = catFilter
    productsAPI.list(params)
      .then(r => setProducts(r.data))
      .catch(() => setError('加载失败'))
      .finally(() => setLoading(false))
  }, [search, catFilter])

  useEffect(() => { load() }, [load])
  useEffect(() => { categoriesAPI.list().then(r => setCategories(r.data)) }, [])

  const handleSave = async (data) => {
    try {
      if (modal === 'new') {
        await productsAPI.create(data)
      } else {
        await productsAPI.update(modal.id, data)
      }
      setModal(null)
      load()
    } catch (err) {
      alert(err.response?.data?.detail || '保存失败')
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('确认下架此商品？')) return
    await productsAPI.delete(id)
    load()
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <div className="search-bar">
            <input className="search-input" placeholder="搜索商品名称/条码..." value={search} onChange={e => setSearch(e.target.value)} />
            <select value={catFilter} onChange={e => setCatFilter(e.target.value)}>
              <option value="">全部分类</option>
              {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          {isAdmin && <button className="btn btn-primary" onClick={() => setModal('new')}>+ 新增商品</button>}
        </div>
        {error && <div className="alert alert-danger" style={{ margin: '12px 20px 0' }}>{error}</div>}
        <div className="text-muted text-sm" style={{ margin: '12px 20px 0' }}>
          以下为全国统一商品目录（价格/成本统一）；各门店库存请到"库存管理"页面查看与调整。
        </div>
        <div className="table-wrap">
          {loading ? (
            <div className="loading">加载中...</div>
          ) : products.length === 0 ? (
            <div className="empty-state"><div className="icon">📦</div><div>暂无商品数据</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>商品名称</th>
                  <th>条码</th>
                  <th>分类</th>
                  <th className="text-right">售价</th>
                  <th className="text-right">进价</th>
                  <th>状态</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {products.map(p => (
                  <tr key={p.id}>
                    <td><div className="fw-bold">{p.name}</div><div className="text-sm text-muted">单位: {p.unit}</div></td>
                    <td className="text-muted text-sm">{p.barcode || '-'}</td>
                    <td>{p.category ? <span className="badge badge-primary">{p.category.name}</span> : <span className="text-muted">-</span>}</td>
                    <td className="text-right fw-bold">¥{p.price.toFixed(2)}</td>
                    <td className="text-right text-muted">¥{(p.cost || 0).toFixed(2)}</td>
                    <td>{!p.is_active ? <span className="badge badge-gray">下架</span> : <span className="badge badge-success">上架</span>}</td>
                    <td>
                      {isAdmin ? (
                        <div className="flex-gap">
                          <button className="btn btn-secondary btn-sm" onClick={() => setModal(p)}>编辑</button>
                          <button className="btn btn-danger btn-sm" onClick={() => handleDelete(p.id)}>下架</button>
                        </div>
                      ) : (
                        <span className="text-muted">-</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {modal && (
        <ProductModal
          product={modal === 'new' ? null : modal}
          categories={categories}
          onSave={handleSave}
          onClose={() => setModal(null)}
        />
      )}
    </div>
  )
}
