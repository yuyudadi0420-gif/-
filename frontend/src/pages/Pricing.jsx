import React, { useEffect, useState } from 'react'
import { pricingAPI } from '../api'
import { useStore } from '../context/StoreContext'

export default function Pricing() {
  const { currentStoreId, currentStore, loading: storeLoading } = useStore()
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!currentStoreId) return
    setLoading(true)
    pricingAPI.suggestions({ store_id: currentStoreId })
      .then(r => setSuggestions(r.data))
      .finally(() => setLoading(false))
  }, [currentStoreId])

  if (storeLoading || loading) return <div className="loading">加载中...</div>

  if (!currentStoreId) {
    return (
      <div className="empty-state">
        <div className="icon">🏷️</div>
        <div>请先在顶部选择一个具体门店/仓库以查看定价建议</div>
      </div>
    )
  }

  return (
    <div>
      <div className="text-muted text-sm mb-4">当前门店：{currentStore?.name}</div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">🏷️ 智能定价建议</span>
          <span className="text-sm text-muted">基于临期库存与滞销分析</span>
        </div>
        <div className="table-wrap">
          {suggestions.length === 0 ? (
            <div className="empty-state"><div className="icon">✅</div><div>暂无需要促销的商品</div></div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>商品</th>
                  <th>分类</th>
                  <th className="text-right">当前库存</th>
                  <th className="text-right">原价</th>
                  <th className="text-right">建议折扣</th>
                  <th className="text-right">建议售价</th>
                  <th>建议原因</th>
                </tr>
              </thead>
              <tbody>
                {suggestions.map(item => (
                  <tr key={item.product_id}>
                    <td className="fw-bold">{item.product_name}</td>
                    <td className="text-muted">{item.category_name || '-'}</td>
                    <td className="text-right">{item.current_stock} {item.unit}</td>
                    <td className="text-right text-muted" style={{ textDecoration: 'line-through' }}>¥{item.current_price.toFixed(2)}</td>
                    <td className="text-right">
                      <span className={`badge ${item.suggested_discount_pct >= 40 ? 'badge-danger' : item.suggested_discount_pct >= 20 ? 'badge-warning' : 'badge-primary'}`}>
                        -{item.suggested_discount_pct}%
                      </span>
                    </td>
                    <td className="text-right fw-bold" style={{ color: 'var(--primary)' }}>¥{item.suggested_price.toFixed(2)}</td>
                    <td className="text-sm text-muted">{item.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
