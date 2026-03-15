import React, { useEffect, useMemo, useState } from 'react';
import { Card, LoadingSpinner } from '../components/Common';
import { usePolling } from '../hooks/useApi';
import { apiService } from '../services/api';
import {
  SeverityDistributionChart,
  ProtocolDistributionChart,
  TrafficTrendChart,
} from '../components/Charts';

type TrendPoint = {
  time: string;
  normal: number;
  malicious: number;
};

export const LandingDashboard: React.FC = () => {
  const { data: trafficMetrics } = usePolling(
    () => apiService.getTrafficMetrics(),
    3000
  );
  const { data: modelStatus } = usePolling(
    () => apiService.getModelStatus(),
    5000
  );
  const { data: alertStats } = usePolling(
    () => apiService.getAlertStats(),
    3000
  );

  const [trendData, setTrendData] = useState<TrendPoint[]>([]);

  useEffect(() => {
    if (!trafficMetrics) {
      return;
    }

    const nextPoint: TrendPoint = {
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
      normal: Math.max(0, trafficMetrics.normal_packets || 0),
      malicious: Math.max(0, trafficMetrics.malicious_packets || 0),
    };

    setTrendData(prev => {
      if (prev.length > 0) {
        const last = prev[prev.length - 1];
        if (last.normal === nextPoint.normal && last.malicious === nextPoint.malicious) {
          return prev;
        }
      }

      const next = [...prev, nextPoint];
      return next.slice(-20);
    });
  }, [trafficMetrics?.normal_packets, trafficMetrics?.malicious_packets, trafficMetrics?.total_packets]);

  const severityData = useMemo(() => {
    if (!alertStats) return [];

    return [
      { name: 'critical', value: alertStats.CRITICAL ?? alertStats.critical ?? 0 },
      { name: 'high', value: alertStats.HIGH ?? alertStats.high ?? 0 },
      { name: 'medium', value: alertStats.MEDIUM ?? alertStats.medium ?? 0 },
      { name: 'low', value: alertStats.LOW ?? alertStats.low ?? 0 },
    ];
  }, [alertStats]);

  const protocolData = trafficMetrics ? Object.entries(trafficMetrics.protocol_distribution || {}).map(([name, packets]) => ({
    name,
    packets,
  })) : [];

  return (
    <div className="space-y-6">
      {/* Header Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-blue-600/20 to-blue-900/10">
          <div className="text-slate-400 text-sm font-medium">Total Traffic</div>
          <div className="text-3xl font-bold mt-2 text-blue-400">
            {trafficMetrics?.total_packets || 0}
          </div>
          <div className="text-xs text-slate-500 mt-2">packets monitored</div>
        </Card>

        <Card className="bg-gradient-to-br from-critical/20 to-red-900/10">
          <div className="text-slate-400 text-sm font-medium">Malicious Packets</div>
          <div className="text-3xl font-bold mt-2 text-critical">
            {trafficMetrics?.malicious_packets || 0}
          </div>
          <div className="text-xs text-slate-500 mt-2">
            {trafficMetrics?.total_packets ? ((trafficMetrics.malicious_packets / trafficMetrics.total_packets) * 100).toFixed(2) : 0}%
          </div>
        </Card>

        <Card className="bg-gradient-to-br from-quantum/20 to-purple-900/10">
          <div className="text-slate-400 text-sm font-medium">Model Status</div>
          <div className="text-2xl font-bold mt-2 text-quantum">
            {modelStatus?.model_type || 'UNKNOWN'}
          </div>
          <div className="text-xs text-slate-500 mt-2">{modelStatus?.active_model || 'N/A'}</div>
        </Card>

        <Card className="bg-gradient-to-br from-high/20 to-orange-900/10">
          <div className="text-slate-400 text-sm font-medium">Alerts</div>
          <div className="text-3xl font-bold mt-2 text-high">
            {(alertStats?.CRITICAL ?? alertStats?.critical ?? 0)
              + (alertStats?.HIGH ?? alertStats?.high ?? 0)
              + (alertStats?.MEDIUM ?? alertStats?.medium ?? 0)
              + (alertStats?.LOW ?? alertStats?.low ?? 0)}
          </div>
          <div className="text-xs text-slate-500 mt-2">total detected</div>
        </Card>
      </div>

      {/* Model Performance and Alert Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Model Performance Snapshot">
          {modelStatus ? (
            <div className="space-y-4">
              <div className="flex justify-between items-center py-2 border-b border-dark-border">
                <span className="text-slate-400">Accuracy</span>
                <span className="text-lg font-bold text-low">{(modelStatus.accuracy * 100).toFixed(2)}%</span>
              </div>
              <div className="flex justify-between items-center py-2 border-b border-dark-border">
                <span className="text-slate-400">Precision</span>
                <span className="text-lg font-bold text-low">{(modelStatus.precision * 100).toFixed(2)}%</span>
              </div>
              <div className="flex justify-between items-center py-2 border-b border-dark-border">
                <span className="text-slate-400">Recall</span>
                <span className="text-lg font-bold text-low">{(modelStatus.recall * 100).toFixed(2)}%</span>
              </div>
              <div className="flex justify-between items-center py-2 border-b border-dark-border">
                <span className="text-slate-400">F1-Score</span>
                <span className="text-lg font-bold text-quantum">{(modelStatus.f1_score * 100).toFixed(2)}%</span>
              </div>
              <div className="text-xs text-slate-500 mt-4">
                Last updated: {new Date(modelStatus.last_updated).toLocaleString()}
              </div>
            </div>
          ) : (
            <LoadingSpinner />
          )}
        </Card>

        <Card title="Alert Severity Distribution">
          {severityData.length > 0 ? (
            <SeverityDistributionChart data={severityData} />
          ) : (
            <LoadingSpinner />
          )}
        </Card>
      </div>

      {/* Traffic Analysis */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Protocol Distribution">
          {protocolData.length > 0 ? (
            <ProtocolDistributionChart data={protocolData} />
          ) : (
            <LoadingSpinner />
          )}
        </Card>

        <Card title="Traffic Trend">
          <TrafficTrendChart data={trendData} />
        </Card>
      </div>

      {/* System Status */}
      <Card title="System Status">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-low animate-pulse"></div>
              <span className="text-sm text-slate-400">Detection Engine</span>
            </div>
            <div className="text-xs text-slate-500">Online & Operating</div>
          </div>
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-low animate-pulse"></div>
              <span className="text-sm text-slate-400">Quantum Simulator</span>
            </div>
            <div className="text-xs text-slate-500">Ready</div>
          </div>
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-low animate-pulse"></div>
              <span className="text-sm text-slate-400">Data Pipeline</span>
            </div>
            <div className="text-xs text-slate-500">Processing</div>
          </div>
        </div>
      </Card>
    </div>
  );
};
