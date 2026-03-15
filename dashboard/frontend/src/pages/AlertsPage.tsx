import React, { useState } from 'react';
import { Card, Badge, Button, LoadingSpinner } from '../components/Common';
import { usePolling } from '../hooks/useApi';
import { apiService, type Alert } from '../services/api';
import clsx from 'clsx';

const severityOrder = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 };

export const AlertsPage: React.FC = () => {
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const { data: alerts, loading } = usePolling(
    () => apiService.getAlerts(100),
    3000
  );

  const sortedAlerts = alerts
    ? [...alerts].sort((a, b) => severityOrder[a.severity] - severityOrder[b.severity])
    : [];

  const handleExport = (format: 'csv' | 'json') => {
    apiService.exportAlerts(format);
  };

  const handleFalsePositive = async (alertId: string) => {
    await apiService.markAlertAsFalsePositive(alertId);
  };

  const getSeverityColor = (severity: string) => {
    const colors = {
      CRITICAL: 'bg-critical/10 text-critical border-critical/30',
      HIGH: 'bg-high/10 text-high border-high/30',
      MEDIUM: 'bg-medium/10 text-medium border-medium/30',
      LOW: 'bg-low/10 text-low border-low/30',
    };
    return colors[severity as keyof typeof colors] || colors.LOW;
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Intrusion Alerts & Logs</h1>
        <div className="space-x-2">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => handleExport('csv')}
          >
            📥 Export CSV
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => handleExport('json')}
          >
            📥 Export JSON
          </Button>
        </div>
      </div>

      <Card title="Detection Alerts">
        {loading ? (
          <LoadingSpinner />
        ) : sortedAlerts.length === 0 ? (
          <div className="text-center py-8 text-slate-400">
            No alerts detected. Network appears clean.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-dark-border">
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Timestamp</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Source IP</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Dest IP</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Attack Type</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Severity</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Confidence</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Action</th>
                </tr>
              </thead>
              <tbody>
                {sortedAlerts.map((alert) => (
                  <React.Fragment key={alert.id}>
                    <tr
                      className={clsx(
                        'border-b border-dark-border hover:bg-dark-border/50 cursor-pointer transition-colors',
                        getSeverityColor(alert.severity)
                      )}
                      onClick={() => setExpandedId(expandedId === alert.id ? null : alert.id)}
                    >
                      <td className="py-3 px-4">{new Date(alert.timestamp).toLocaleString()}</td>
                      <td className="py-3 px-4 font-mono text-xs">{alert.source_ip}</td>
                      <td className="py-3 px-4 font-mono text-xs">{alert.dest_ip}</td>
                      <td className="py-3 px-4">{alert.attack_type}</td>
                      <td className="py-3 px-4">
                        <Badge severity={alert.severity.toLowerCase() as any}>
                          {alert.severity}
                        </Badge>
                      </td>
                      <td className="py-3 px-4 font-bold">
                        {(alert.confidence * 100).toFixed(1)}%
                      </td>
                      <td className="py-3 px-4">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleFalsePositive(alert.id);
                          }}
                        >
                          ✓
                        </Button>
                      </td>
                    </tr>

                    {expandedId === alert.id && (
                      <tr className="bg-dark-border/30 border-b border-dark-border">
                        <td colSpan={7} className="py-4 px-4">
                          <div className="space-y-3">
                            <div>
                              <h4 className="text-sm font-semibold text-slate-300 mb-2">Packet Details</h4>
                              <pre className="bg-dark-bg p-3 rounded border border-dark-border text-xs overflow-auto max-h-64 text-slate-400">
                                {alert.packet_details}
                              </pre>
                            </div>
                            <div className="grid grid-cols-2 gap-4 text-sm">
                              <div>
                                <span className="text-slate-400">Source IP:</span>
                                <span className="font-mono ml-2">{alert.source_ip}</span>
                              </div>
                              <div>
                                <span className="text-slate-400">Destination IP:</span>
                                <span className="font-mono ml-2">{alert.dest_ip}</span>
                              </div>
                              <div>
                                <span className="text-slate-400">Attack Type:</span>
                                <span className="ml-2">{alert.attack_type}</span>
                              </div>
                              <div>
                                <span className="text-slate-400">Confidence:</span>
                                <span className="ml-2 font-bold">{(alert.confidence * 100).toFixed(2)}%</span>
                              </div>
                            </div>
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Card title="Alert Statistics">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center py-4 bg-critical/10 rounded border border-critical/30">
            <div className="text-2xl font-bold text-critical">
              {sortedAlerts.filter(a => a.severity === 'CRITICAL').length}
            </div>
            <div className="text-xs text-slate-400 mt-2">CRITICAL</div>
          </div>
          <div className="text-center py-4 bg-high/10 rounded border border-high/30">
            <div className="text-2xl font-bold text-high">
              {sortedAlerts.filter(a => a.severity === 'HIGH').length}
            </div>
            <div className="text-xs text-slate-400 mt-2">HIGH</div>
          </div>
          <div className="text-center py-4 bg-medium/10 rounded border border-medium/30">
            <div className="text-2xl font-bold text-medium">
              {sortedAlerts.filter(a => a.severity === 'MEDIUM').length}
            </div>
            <div className="text-xs text-slate-400 mt-2">MEDIUM</div>
          </div>
          <div className="text-center py-4 bg-low/10 rounded border border-low/30">
            <div className="text-2xl font-bold text-low">
              {sortedAlerts.filter(a => a.severity === 'LOW').length}
            </div>
            <div className="text-xs text-slate-400 mt-2">LOW</div>
          </div>
        </div>
      </Card>
    </div>
  );
};
