import React, { useState, useEffect } from 'react';
import { Wifi, WifiOff, Play, Square, RefreshCw, AlertTriangle } from 'lucide-react';
import { apiService } from '../services/api';
import { usePolling } from '../hooks/useApi';

interface NetworkInterface {
  id: string;
  name: string;
  description: string;
}

interface CaptureStatus {
  active: boolean;
  available: boolean;
  interface: string;
  statistics: {
    total_packets: number;
    total_bytes: number;
    active_flows: number;
    average_packet_size: number;
    protocol_distribution: Record<string, number>;
    monitoring: boolean;
    interface: string;
  };
}

interface NetworkFlow {
  source_ip: string;
  dest_ip: string;
  dest_port?: number;
  protocol: string;
  packets: number;
  bytes: number;
  duration: number;
  packets_per_sec: number;
}

interface FlowsResponse {
  flows: NetworkFlow[];
  total: number;
}

const LiveCapturePage: React.FC = () => {
  const [interfaces, setInterfaces] = useState<NetworkInterface[]>([]);
  const [selectedInterface, setSelectedInterface] = useState<string>('');
  const [captureStatus, setCaptureStatus] = useState<CaptureStatus | null>(null);
  const [flows, setFlows] = useState<NetworkFlow[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [scapyAvailable, setScapyAvailable] = useState(true);

  // Fetch available network interfaces
  const fetchInterfaces = async () => {
    try {
      const response = await apiService.getCaptureInterfaces();
      const data = response.data;
      
      if (data.success) {
        // interfaces now have id, name, description
        const ifaceList: NetworkInterface[] = data.interfaces.map((iface: any) => ({
          id: iface.id || iface,
          name: iface.name || iface.id || iface,
          description: iface.description || ''
        }));
        setInterfaces(ifaceList);
        // Use the first interface's id as default
        const defaultId = data.default || (ifaceList.length > 0 ? ifaceList[0].id : '');
        setSelectedInterface(defaultId);
        setScapyAvailable(true);
      } else {
        setError(data.error || 'Scapy not available');
        setScapyAvailable(false);
      }
    } catch (err) {
      console.error('Failed to fetch interfaces:', err);
      setError('Failed to load network interfaces');
    }
  };

  // Poll capture status
  const { data: statusData } = usePolling(
    () => apiService.getCaptureStatus(),
    3000, // Every 3 seconds
    [captureStatus?.active]
  );

  // Poll flows when capture is active
  const { data: flowsData } = usePolling(
    () => apiService.getCaptureFlows(50),
    5000, // Every 5 seconds
    [captureStatus?.active]
  );

  useEffect(() => {
    fetchInterfaces();
  }, []);

  useEffect(() => {
    if (statusData) {
      setCaptureStatus(statusData);
    }
  }, [statusData]);

  useEffect(() => {
    if (flowsData) {
      setFlows(flowsData.flows);
    }
  }, [flowsData]);

  const handleStartCapture = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiService.startCapture(selectedInterface || undefined);
      
      if (response.data.success) {
        // Fetch status immediately after starting
        const statusRes = await apiService.getCaptureStatus();
        setCaptureStatus(statusRes.data);
      }
    } catch (err: any) {
      console.error('Failed to start capture:', err);
      setError(err.response?.data?.detail || 'Failed to start packet capture');
    } finally {
      setLoading(false);
    }
  };

  const handleStopCapture = async () => {
    setLoading(true);
    setError(null);
    try {
      await apiService.stopCapture();
      const statusRes = await apiService.getCaptureStatus();
      setCaptureStatus(statusRes.data);
    } catch (err) {
      console.error('Failed to stop capture:', err);
      setError('Failed to stop packet capture');
    } finally {
      setLoading(false);
    }
  };

  const handleResetData = async () => {
    setLoading(true);
    try {
      await apiService.resetCapture();
      setFlows([]);
      const statusRes = await apiService.getCaptureStatus();
      setCaptureStatus(statusRes.data);
    } catch (err) {
      console.error('Failed to reset capture data:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatBytes = (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
  };

  const isActive = captureStatus?.active ?? false;
  const stats = captureStatus?.statistics;

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Live Packet Capture</h1>
        <p className="text-gray-400">Capture and analyze real-time network traffic from your system</p>
      </div>

      {/* Scapy Warning */}
      {!scapyAvailable && (
        <div className="bg-yellow-900/30 border border-yellow-700 rounded-lg p-4 flex items-start gap-3">
          <AlertTriangle className="text-yellow-500 flex-shrink-0 mt-1" size={20} />
          <div className="flex-1">
            <h3 className="text-yellow-500 font-semibold mb-1">Scapy Not Available</h3>
            <p className="text-gray-300 text-sm mb-2">
              Packet capture requires Scapy. Install it to enable live network monitoring.
            </p>
            <code className="bg-black/30 px-3 py-1 rounded text-sm text-gray-300">
              pip install scapy
            </code>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-red-900/30 border border-red-700 rounded-lg p-4">
          <p className="text-red-400">{error}</p>
        </div>
      )}

      {/* Control Panel */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            {isActive ? (
              <Wifi className="text-green-500" size={24} />
            ) : (
              <WifiOff className="text-gray-500" size={24} />
            )}
            <div>
              <h2 className="text-xl font-semibold text-white">Capture Control</h2>
              <p className="text-sm text-gray-400">
                Status: <span className={isActive ? 'text-green-500' : 'text-gray-500'}>
                  {isActive ? 'Active' : 'Inactive'}
                </span>
              </p>
            </div>
          </div>
          
          <div className="flex gap-3">
            {!isActive ? (
              <button
                onClick={handleStartCapture}
                disabled={loading || !scapyAvailable || interfaces.length === 0}
                className="flex items-center gap-2 px-4 py-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg text-white font-medium transition-colors"
              >
                <Play size={18} />
                Start Capture
              </button>
            ) : (
              <button
                onClick={handleStopCapture}
                disabled={loading}
                className="flex items-center gap-2 px-4 py-2 bg-red-600 hover:bg-red-700 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg text-white font-medium transition-colors"
              >
                <Square size={18} />
                Stop Capture
              </button>
            )}
            
            <button
              onClick={handleResetData}
              disabled={loading || isActive}
              className="flex items-center gap-2 px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-700 disabled:cursor-not-allowed disabled:opacity-50 rounded-lg text-white font-medium transition-colors"
            >
              <RefreshCw size={18} />
              Reset
            </button>
          </div>
        </div>

        {/* Interface Selection */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-300">
            Network Interface
          </label>
          <select
            value={selectedInterface}
            onChange={(e) => setSelectedInterface(e.target.value)}
            disabled={isActive || interfaces.length === 0}
            className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {interfaces.length === 0 ? (
              <option>No interfaces available</option>
            ) : (
              interfaces.map((iface) => (
                <option key={iface.id} value={iface.id} title={iface.description}>
                  {iface.name}{iface.description ? ` - ${iface.description}` : ''}
                </option>
              ))
            )}
          </select>
        </div>
      </div>

      {/* Statistics */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-gray-400 text-sm mb-1">Total Packets</div>
            <div className="text-2xl font-bold text-white">{stats.total_packets.toLocaleString()}</div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-gray-400 text-sm mb-1">Total Traffic</div>
            <div className="text-2xl font-bold text-white">{formatBytes(stats.total_bytes)}</div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-gray-400 text-sm mb-1">Active Flows</div>
            <div className="text-2xl font-bold text-white">{stats.active_flows}</div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-gray-400 text-sm mb-1">Avg Packet Size</div>
            <div className="text-2xl font-bold text-white">{stats.average_packet_size.toFixed(0)} B</div>
          </div>
        </div>
      )}

      {/* Protocol Distribution */}
      {stats && stats.protocol_distribution && Object.keys(stats.protocol_distribution).length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-lg font-semibold text-white mb-4">Protocol Distribution</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {Object.entries(stats.protocol_distribution).map(([protocol, count]) => (
              <div key={protocol} className="bg-gray-700/50 rounded-lg p-3">
                <div className="text-gray-400 text-xs mb-1">{protocol}</div>
                <div className="text-xl font-bold text-white">{count}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Live Flows Table */}
      <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
        <div className="p-4 border-b border-gray-700">
          <h3 className="text-lg font-semibold text-white">Active Network Flows</h3>
          <p className="text-sm text-gray-400 mt-1">
            {flows.length > 0 ? `Showing ${flows.length} active flows` : 'No active flows'}
          </p>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-700/50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-300 uppercase">Source IP</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-300 uppercase">Dest IP</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-300 uppercase">Port</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-300 uppercase">Protocol</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-300 uppercase">Packets</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-300 uppercase">Bytes</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-300 uppercase">Duration</th>
                <th className="px-4 py-3 text-right text-xs font-medium text-gray-300 uppercase">PPS</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700">
              {flows.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-8 text-center text-gray-500">
                    {isActive ? 'Waiting for network traffic...' : 'Start capture to see live flows'}
                  </td>
                </tr>
              ) : (
                flows.map((flow, index) => (
                  <tr key={index} className="hover:bg-gray-700/30">
                    <td className="px-4 py-3 text-sm text-gray-300 font-mono">{flow.source_ip}</td>
                    <td className="px-4 py-3 text-sm text-gray-300 font-mono">{flow.dest_ip}</td>
                    <td className="px-4 py-3 text-sm text-gray-300">{flow.dest_port || '-'}</td>
                    <td className="px-4 py-3 text-sm">
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        flow.protocol === 'TCP' ? 'bg-blue-900/50 text-blue-400' :
                        flow.protocol === 'UDP' ? 'bg-green-900/50 text-green-400' :
                        flow.protocol === 'ICMP' ? 'bg-yellow-900/50 text-yellow-400' :
                        'bg-gray-700 text-gray-400'
                      }`}>
                        {flow.protocol}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-300 text-right">{flow.packets}</td>
                    <td className="px-4 py-3 text-sm text-gray-300 text-right">{formatBytes(flow.bytes)}</td>
                    <td className="px-4 py-3 text-sm text-gray-300 text-right">{flow.duration}s</td>
                    <td className="px-4 py-3 text-sm text-gray-300 text-right">{flow.packets_per_sec.toFixed(1)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default LiveCapturePage;
