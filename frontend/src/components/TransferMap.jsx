import React, { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import * as echarts from 'echarts'

// 主要门店/仓库所在城市坐标（经度, 纬度）
const STORE_COORDS = {
  '北京旗舰店': [116.40, 39.90],
  '上海浦东店': [121.47, 31.23],
  '广州天河店': [113.26, 23.13],
  '成都春熙店': [104.06, 30.67],
  '武汉中央仓': [114.31, 30.52],
}

let mapRegistered = false

export default function TransferMap({ recommendations, stores }) {
  const [ready, setReady] = useState(mapRegistered)

  useEffect(() => {
    if (mapRegistered) { setReady(true); return }
    fetch('/maps/china.json')
      .then(r => r.json())
      .then(geo => {
        echarts.registerMap('china', geo)
        mapRegistered = true
        setReady(true)
      })
  }, [])

  if (!ready) {
    return <div className="loading">地图加载中...</div>
  }

  const storePoints = stores
    .filter(s => STORE_COORDS[s.name])
    .map(s => ({
      name: s.name,
      value: STORE_COORDS[s.name],
      itemStyle: { color: s.store_type === 'warehouse' ? '#f59e0b' : '#3a6df0' },
    }))

  const maxQty = Math.max(1, ...recommendations.map(r => r.quantity))

  const lines = recommendations
    .filter(r => STORE_COORDS[r.from_store_name] && STORE_COORDS[r.to_store_name])
    .map(r => {
      const width = 1.5 + (r.quantity / maxQty) * 6
      return {
        coords: [STORE_COORDS[r.from_store_name], STORE_COORDS[r.to_store_name]],
        rec: r,
        lineStyle: { width, color: '#5b8cff', opacity: 0.55, curveness: 0.25 },
      }
    })

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        if (params.seriesType === 'lines') {
          const r = params.data.rec
          return `<b>${r.product_name}</b><br/>${r.from_store_name} → ${r.to_store_name}<br/>建议调拨: <b>${r.quantity} ${r.unit}</b><br/><span style="color:#999;font-size:12px">${r.reason}</span>`
        }
        return params.name
      },
    },
    geo: {
      map: 'china',
      roam: true,
      zoom: 1.1,
      itemStyle: {
        areaColor: '#f0f4ff',
        borderColor: '#c9d6f0',
      },
      emphasis: { itemStyle: { areaColor: '#e0e9ff' } },
      label: { show: false },
    },
    series: [
      {
        type: 'lines',
        coordinateSystem: 'geo',
        zlevel: 2,
        effect: {
          show: true,
          period: 4,
          trailLength: 0.4,
          symbol: 'arrow',
          symbolSize: 7,
          color: '#ff7a45',
        },
        data: lines,
      },
      {
        name: '门店',
        type: 'effectScatter',
        coordinateSystem: 'geo',
        zlevel: 3,
        symbolSize: 12,
        rippleEffect: { brushType: 'stroke' },
        label: {
          show: true,
          position: 'right',
          formatter: '{b}',
          color: '#333',
          fontSize: 11,
        },
        data: storePoints,
      },
    ],
  }

  return <ReactECharts option={option} style={{ height: 460 }} notMerge={true} />
}
