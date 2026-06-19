import React, { useEffect, useState } from 'react'
import { transactionsAPI } from '../api'

function DetailModal({ txn, onClose }) {
  return (
    <div className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <div>
            <div className="modal-title">交易详情</div>
            <div className="text-sm text-muted">{txn.transaction_no}</div>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <div className="modal-body">
          <table style={{ width: '100%', marginBottom: 12 }}>
            <thead>
              <tr>
                <th>商品</th>
                <th className="text-right">单价</th>
                <th className="text-right">数量</th>
                <th className="text-right">小计</th>
              </tr>
            </thead>
            <tbody>
              {txn.items.map(i => (
                <tr key={i.id}>
                  <td>{i.product_name}</td>
                  <td className="text-right">¥{i.unit_price.toFixed(2)}</td>
                  <td className="text-right">{i.quantity}</td>
                  <td className="text-right">¥{i.subtotal.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ borderTop: '1px solid var(--gray-200)', paddingTop: 12 }}>
            <div className="flex-between"><span className="text-muted">小计</span><span>¥{txn.subtotal.toFixed(2)}</span></div>
            <div className="flex-between"><span className="text-muted">优惠</span><span className="text-danger">-¥{txn.discount_amount.toFixed(2)}</span></div>
            <div className="flex-between" style={{ fontWeight: 700, fontSize: 16, marginTop: 8 }}>
              <span>实收</span><span style={{ color: 'var(--primary)' }}>¥{txn.total_amount.toFixed(2)}</span>
            </div>
            <div className="flex-between mt-4 text-muted text-sm">
              <span>支付方式: {txn.payment_method}</span>
              <span>收银员: {txn.cashier}</span>
            </div>
            <div className="text-muted text-sm mt-4">{new Date(txn.created_at).toLocaleString('zh-CN')}</div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function Transactions() {
  const [txns, setTxns] = useState([])
  const [todaySummary, setTodaySummary] = useState(null)
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      transactionsAPI.list({ limit: 100 }),
      transactionsAPI.todaySummary(),
    ]).then(([t, s]) => {
      setTxns(t.data)
      setTodaySummary(s.data)
    }).finally(() => setLoading(false))
  }, [])

  const payBadge = { '现金': 'badge-gray', '微信': 'badge-success', '支付宝': 'badge-primary', '银行卡': 'badge-warning' }

  return (
    <div>
      {todaySummary && (
        <div className="stats-grid" style={{ marginBottom: 16 }}>
          <div className="stat-card">
            <div className="stat-label">今日订单数</div>
            <div className="stat-value">{todaySummary.count}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">今日营业额</div>
            <div className="stat-value" style={{ color: 'var(--primary)' }}>¥{todaySummary.total.toFixed(2)}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">今日优惠合计</div>
            <div className="stat-value" style={{ color: 'var(--danger)' }}>¥{todaySummary.discount.toFixed(2)}</div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="card-header">
          <span className="card-title">交易记录（最近100笔）</span>
        </div>
        {loading ? <div className="loading">加载中...</div> : (
          <div className="table-wrap">
            {txns.length === 0 ? (
              <div className="empty-state"><div className="icon">📋</div><div>暂无交易记录</div></div>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>交易单号</th>
                    <th className="text-right">金额</th>
                    <th className="text-right">优惠</th>
                    <th className="text-right">实收</th>
                    <th>支付方式</th>
                    <th>收银员</th>
                    <th>时间</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {txns.map(t => (
                    <tr key={t.id}>
                      <td className="text-sm text-muted">{t.transaction_no}</td>
                      <td className="text-right">¥{t.subtotal.toFixed(2)}</td>
                      <td className="text-right text-danger">{t.discount_amount > 0 ? `-¥${t.discount_amount.toFixed(2)}` : '-'}</td>
                      <td className="text-right fw-bold" style={{ color: 'var(--primary)' }}>¥{t.total_amount.toFixed(2)}</td>
                      <td><span className={`badge ${payBadge[t.payment_method] || 'badge-gray'}`}>{t.payment_method}</span></td>
                      <td className="text-muted">{t.cashier}</td>
                      <td className="text-sm text-muted">{new Date(t.created_at).toLocaleString('zh-CN')}</td>
                      <td><button className="btn btn-secondary btn-sm" onClick={() => setSelected(t)}>详情</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}
      </div>

      {selected && <DetailModal txn={selected} onClose={() => setSelected(null)} />}
    </div>
  )
}
