import React from 'react';
import { PieChart, Pie, Cell, Legend, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, LineChart, Line } from 'recharts';
import clsx from 'clsx';

const COLORS = {
  critical: '#ef4444',
  high: '#f97316',
  medium: '#eab308',
  low: '#22c55e',
  normal: '#3b82f6',
  malicious: '#ef4444',
};

export const SeverityDistributionChart: React.FC<{ data: any[] }> = ({ data }) => {
  const sanitizedData = (data || []).filter(item => (item?.value || 0) > 0);
  const total = sanitizedData.reduce((sum, item) => sum + (item.value || 0), 0);

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart margin={{ top: 8, right: 8, left: 8, bottom: 8 }}>
        <Pie
          data={sanitizedData}
          cx="50%"
          cy="50%"
          innerRadius={55}
          outerRadius={95}
          paddingAngle={3}
          stroke="transparent"
          labelLine={false}
          label={false}
          dataKey="value"
          isAnimationActive={true}
        >
          {sanitizedData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[entry.name as keyof typeof COLORS] || '#999'} />
          ))}
        </Pie>
        <Tooltip
          formatter={(value: number, name: string) => {
            const percentage = total > 0 ? ((Number(value) / total) * 100).toFixed(1) : '0.0';
            return [`${value} (${percentage}%)`, String(name).toUpperCase()];
          }}
          contentStyle={{
            backgroundColor: '#1e293b',
            border: '1px solid #334155',
            borderRadius: '8px',
            color: '#e2e8f0',
          }}
        />
        <Legend formatter={(value) => String(value).toUpperCase()} />
      </PieChart>
    </ResponsiveContainer>
  );
};

export const ProtocolDistributionChart: React.FC<{ data: any[] }> = ({ data }) => (
  <ResponsiveContainer width="100%" height={300}>
    <BarChart data={data}>
      <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
      <XAxis dataKey="name" stroke="#94a3b8" />
      <YAxis stroke="#94a3b8" />
      <Tooltip
        contentStyle={{
          backgroundColor: '#1e293b',
          border: '1px solid #334155',
          borderRadius: '8px',
          color: '#e2e8f0',
        }}
      />
      <Bar dataKey="packets" fill="#a78bfa" />
    </BarChart>
  </ResponsiveContainer>
);

export const TrafficTrendChart: React.FC<{ data: any[] }> = ({ data }) => (
  <ResponsiveContainer width="100%" height={300}>
    <LineChart data={data}>
      <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
      <XAxis dataKey="time" stroke="#94a3b8" />
      <YAxis stroke="#94a3b8" />
      <Tooltip
        contentStyle={{
          backgroundColor: '#1e293b',
          border: '1px solid #334155',
          borderRadius: '8px',
          color: '#e2e8f0',
        }}
      />
      <Line type="monotone" dataKey="normal" stroke="#22c55e" strokeWidth={2} />
      <Line type="monotone" dataKey="malicious" stroke="#ef4444" strokeWidth={2} />
    </LineChart>
  </ResponsiveContainer>
);

export const HeatmapMatrix: React.FC<{
  data: number[][];
  labels?: string[];
}> = ({ data, labels }) => {
  const getColor = (value: number) => {
    if (value > 0.8) return 'bg-critical/80';
    if (value > 0.6) return 'bg-high/70';
    if (value > 0.4) return 'bg-medium/60';
    if (value > 0.2) return 'bg-low/50';
    return 'bg-slate-700/30';
  };

  return (
    <div className="overflow-x-auto">
      <div className="inline-block">
        {data.map((row, i) => (
          <div key={i} className="flex">
            {row.map((value, j) => (
              <div
                key={`${i}-${j}`}
                className={clsx('w-12 h-12 flex items-center justify-center text-xs font-bold cursor-pointer hover:opacity-80 transition-opacity', getColor(value))}
                title={`${labels?.[i] || `F${i}`} - ${labels?.[j] || `F${j}`}: ${value.toFixed(2)}`}
              >
                {(value * 100).toFixed(0)}
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
};

export const AccuracyComparison: React.FC<{
  classical: number;
  quantum: number;
}> = ({ classical, quantum }) => {
  const data = [
    { name: 'Classical', accuracy: (classical * 100).toFixed(2) },
    { name: 'Quantum', accuracy: (quantum * 100).toFixed(2) },
  ];

  return (
    <ResponsiveContainer width="100%" height={250}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
        <XAxis dataKey="name" stroke="#94a3b8" />
        <YAxis stroke="#94a3b8" domain={[0, 100]} />
        <Tooltip
          contentStyle={{
            backgroundColor: '#1e293b',
            border: '1px solid #334155',
            borderRadius: '8px',
            color: '#e2e8f0',
          }}
        />
        <Bar dataKey="accuracy" fill="#a78bfa" />
      </BarChart>
    </ResponsiveContainer>
  );
};
