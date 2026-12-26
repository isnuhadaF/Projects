import { useEffect, useRef, useState } from 'react'
import * as echarts from 'echarts'

import {
  Activity,
  Pause,
  Play,
  Trash2,
  Film,
  Download,
  Zap,
  Network,
  AlertTriangle,
  Shield,
  Globe,
  Cpu,
  HardDrive,
  TrendingDown,
} from 'lucide-react'

import './App.css'

const protocols = [
  'TCP',
  'UDP',
  'HTTP',
  'HTTPS',
  'DNS',
  'ICMP',
  'SSH',
  'FTP',
]

const sources = [
  ['192.168.1.100', '37'],
  ['192.168.1.1', '35'],
  ['142.250.185.46', '35'],
  ['10.0.0.50', '32'],
  ['13.107.42.14', '32'],
]

const ports = [
  ['0', '', '58'],
  ['22', 'SSH', '51'],
  ['53', 'DNS', '42'],
  ['443', 'HTTPS', '31'],
  ['80', 'HTTP', '27'],
]

const protocolDistribution = [
  ['TCP', 63, '12.6%'],
  ['UDP', 52, '10.4%'],
  ['HTTP', 129, '25.8%'],
  ['DNS', 60, '12.0%'],
]

const trafficMetrics = [
  ['Unique Sources', '180'],
  ['Unique Destinations', '153'],
  ['Unique Ports', '159'],
  ['Avg Packet Size', '843.06 B'],
  ['Active Connections', '499'],
]

type Tab = 'Live Stream' | 'Statistics' | 'Connections' | 'Map'

function App() {
  const [activeTab, setActiveTab] = useState<Tab>('Statistics')
  const [paused, setPaused] = useState(false)
  const [selectedProtocols, setSelectedProtocols] = useState<string[]>(protocols)

  const toggleProtocol = (protocol: string) => {
    setSelectedProtocols(current =>
      current.includes(protocol)
        ? current.filter(item => item !== protocol)
        : [...current, protocol],
    )
  }

  return (
    <main className="dashboard">

      {/* HEADER */}

      <header className="dashboard-header">
        <div>
          <h1 className="app-title">
            <Activity size={27} strokeWidth={1.5} />
            Network Traffic Analyzer
          </h1>

          <p className="app-subtitle">
            Real-time packet monitoring and analysis
          </p>
        </div>

        <div className="header-controls">
          <button
            className="control-button"
            onClick={() => setPaused(!paused)}
          >
            {paused ? <Play size={14} /> : <Pause size={14} />}
            {paused ? 'Resume' : 'Pause'}
          </button>

          <button
            className="control-button"
            onClick={() => setSelectedProtocols(protocols)}
          >
            <Trash2 size={14} />
            Clear
          </button>

          <button className="control-button">
            <Film size={14} />
            Replay
          </button>

          <button className="control-button">
            <Download size={14} />
            Export
          </button>
        </div>
      </header>

      {/* METRIC CARDS */}

      <section className="metric-grid">

        <MetricCard
          title="Total Packets"
          value="500"
          icon={<Zap />}
          color="blue"
        />

        <MetricCard
          title="Total Bytes"
          value="411.65 KB"
          icon={<Activity />}
          color="green"
        />

        <MetricCard
          title="Packets/sec"
          value="3.4 pkt/s"
          icon={<Network />}
          color="purple"
        />

        <MetricCard
          title="Suspicious"
          value="20"
          icon={<AlertTriangle />}
          color="red"
        />

      </section>

      {/* TRANSFER SPEED AND PROTOCOL FILTERS */}

      <section className="overview-row">

        <div className="transfer-gauges">
          <TransferGauge
            direction="Download"
            percentage={3}
            speed="2.66 KB/s"
            type="download"
          />

          <TransferGauge
            direction="Upload"
            percentage={1}
            speed="1.06 KB/s"
            type="upload"
          />
        </div>

        <div className="protocol-filter-panel">
          <h3>Protocol Filters</h3>

          <div className="protocol-buttons">
            {protocols.map(protocol => (
              <button
                key={protocol}
                className={`protocol-button protocol-${protocol.toLowerCase()} ${
                  selectedProtocols.includes(protocol) ? 'selected' : 'muted'
                }`}
                onClick={() => toggleProtocol(protocol)}
              >
                {protocol}
              </button>
            ))}
          </div>
        </div>

      </section>

      {/* NAVIGATION */}

      <nav className="dashboard-tabs">
        {(
          ['Live Stream', 'Statistics', 'Connections', 'Map'] as Tab[]
        ).map(tab => (
          <button
            key={tab}
            className={`tab-button ${activeTab === tab ? 'active' : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab}
          </button>
        ))}
      </nav>

      {/* TAB CONTENT */}

      {activeTab === 'Statistics' && <StatisticsView />}

      {activeTab === 'Live Stream' && (
        <EmptyView
          title="Live Packet Stream"
          description="Captured packets will appear here when the capture engine is connected."
        />
      )}

      {activeTab === 'Connections' && (
        <EmptyView
          title="Network Connections"
          description="Active network connections will appear here."
        />
      )}

      {activeTab === 'Map' && (
        <EmptyView
          title="Network Map"
          description="Network topology visualisation will appear here."
        />
      )}

      {/* FOOTER */}

      <footer className="dashboard-footer">
        <span>Network Traffic Analyzer</span>
        <span>
          {paused ? 'Capture Paused' : 'Sample Dashboard Data'}
        </span>
      </footer>

    </main>
  )
}

/* METRIC CARD */

function MetricCard({
  title,
  value,
  icon,
  color,
}: {
  title: string
  value: string
  icon: React.ReactNode
  color: string
}) {
  return (
    <article className="metric-card">
      <div className="metric-information">
        <span>{title}</span>
        <strong>{value}</strong>
      </div>

      <div className={`metric-icon ${color}`}>
        {icon}
      </div>
    </article>
  )
}

/* TRANSFER GAUGE */

function TransferGauge({
  direction,
  percentage,
  speed,
  type,
}: {
  direction: string
  percentage: number
  speed: string
  type: 'download' | 'upload'
}) {
  return (
    <div className="transfer-gauge">
      <div className={`gauge-circle ${type}`}>
        <div className="gauge-content">
          <strong>{percentage}%</strong>
          <span>{speed}</span>
        </div>
      </div>

      <span className="gauge-label">{direction}</span>
    </div>
  )
}

/* STATISTICS VIEW */

function StatisticsView() {
  return (
    <>
      <section className="statistics-top">

        {/* NETWORK HEALTH */}

        <article className="statistics-card health-card">
          <h3>
            <Shield size={17} />
            Network Health Score
          </h3>

          <div className="health-score">
            <div>
              <strong>50</strong>
              <span>Fair</span>
            </div>

            <Shield size={42} />
          </div>

          <div className="health-progress">
            <div style={{ width: '50%' }} />
          </div>

          <p>
            Based on 20 suspicious packets and 180 unique sources
          </p>
        </article>

        {/* TOP TRAFFIC SOURCES */}

        <article className="statistics-card">
          <h3>
            <Globe size={17} />
            Top Traffic Sources
          </h3>

          <div className="rank-list">
            {sources.map(([address, count], index) => (
              <div className="rank-row" key={address}>
                <span className="rank-number">{index + 1}</span>
                <span className="source-address">{address}</span>
                <span className="packet-count">
                  {count} packets
                </span>
                <TrendingDown size={14} className="trend-icon" />
              </div>
            ))}
          </div>
        </article>

        {/* TOP DESTINATION PORTS */}

        <article className="statistics-card">
          <h3>
            <Cpu size={17} />
            Top Destination Ports
          </h3>

          <div className="rank-list">
            {ports.map(([port, service, count], index) => (
              <div className="rank-row" key={port}>
                <span className="rank-number">{index + 1}</span>

                <span className="port-address">
                  {port}
                  {service && <small>({service})</small>}
                </span>

                <span className="packet-count">
                  {count} packets
                </span>
              </div>
            ))}
          </div>
        </article>

      </section>

      {/* TRAFFIC METRICS AND PROTOCOL DISTRIBUTION */}

      <section className="statistics-bottom">

        <article className="statistics-card traffic-metrics-card">
          <h3>
            <HardDrive size={17} />
            Traffic Metrics
          </h3>

          <div className="traffic-metrics-list">
            {trafficMetrics.map(([label, value]) => (
              <div className="traffic-metric-row" key={label}>
                <span>{label}</span>
                <strong>{value}</strong>
              </div>
            ))}
          </div>
        </article>

        <article className="statistics-card distribution-card">
          <h3>Protocol Distribution</h3>

          <div className="distribution-list">
            {protocolDistribution.map(([protocol, count, percentage]) => (
              <div className="distribution-row" key={protocol}>
                <div className="distribution-label">
                  <span>{protocol}</span>
                  <span>
                    {count} ({percentage})
                  </span>
                </div>

                <div className="distribution-track">
                  <div
                    className="distribution-fill"
                    style={{ width: percentage as string }}
                  />
                </div>
              </div>
            ))}
          </div>
        </article>

      </section>

      {/* TRAFFIC INTENSITY */}

      <section className="statistics-card intensity-card">
        <h3>Traffic Intensity (Last 24h)</h3>
        <TrafficIntensityChart />
      </section>
    </>
  )
}

/* TRAFFIC INTENSITY CHART - ECHARTS */

function TrafficIntensityChart() {
  const chartRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const element = chartRef.current
    if (!element) return

    const chart = echarts.init(element)

    const hours = [
      '00:00', '01:00', '02:00', '03:00',
      '04:00', '05:00', '06:00', '07:00',
      '08:00', '09:00', '10:00', '11:00',
      '12:00', '13:00', '14:00', '15:00',
      '16:00', '17:00', '18:00', '19:00',
      '20:00', '21:00', '22:00', '23:00',
    ]

    const packetCounts = [
      12, 18, 15, 22, 19, 28,
      35, 31, 42, 38, 55, 49,
      63, 58, 72, 68, 81, 75,
      64, 57, 46, 39, 28, 21,
    ]

    chart.setOption({
      animation: true,

      tooltip: {
        trigger: 'axis',
        backgroundColor: '#151b26',
        borderColor: '#293447',
        textStyle: {
          color: '#e5edf5',
        },
        formatter: (params: any) => {
          const point = params[0]

          return `
            <div>
              <strong>${point.axisValue}</strong>
              <br />
              ${point.value} packets
            </div>
          `
        },
      },

      grid: {
        left: '2%',
        right: '3%',
        top: '12%',
        bottom: '12%',
        containLabel: true,
      },

      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: hours,

        axisLine: {
          lineStyle: {
            color: '#293447',
          },
        },

        axisLabel: {
          color: '#78869a',
          interval: 3,
        },

        axisTick: {
          show: false,
        },
      },

      yAxis: {
        type: 'value',

        axisLabel: {
          color: '#78869a',
        },

        splitLine: {
          lineStyle: {
            color: 'rgba(120, 134, 154, 0.12)',
          },
        },
      },

      series: [
        {
          name: 'Packets',
          type: 'line',
          smooth: true,
          data: packetCounts,

          symbol: 'none',

          lineStyle: {
            color: '#42b8ed',
            width: 2.5,
          },

          areaStyle: {
            color: new echarts.graphic.LinearGradient(
              0,
              0,
              0,
              1,
              [
                {
                  offset: 0,
                  color: 'rgba(66, 184, 237, 0.28)',
                },
                {
                  offset: 1,
                  color: 'rgba(66, 184, 237, 0.01)',
                },
              ],
            ),
          },
        },
      ],
    })

    const observer = new ResizeObserver(() => {
      chart.resize()
    })

    observer.observe(element)

    return () => {
      observer.disconnect()
      chart.dispose()
    }
  }, [])

  return (
    <div
      ref={chartRef}
      className="traffic-intensity-chart"
      role="img"
      aria-label="Traffic intensity over the last 24 hours"
    />
  )
}

/* EMPTY VIEWS */

function EmptyView({
  title,
  description,
}: {
  title: string
  description: string
}) {
  return (
    <section className="statistics-card empty-view">
      <Activity size={30} />
      <h2>{title}</h2>
      <p>{description}</p>
    </section>
  )
}

export default App