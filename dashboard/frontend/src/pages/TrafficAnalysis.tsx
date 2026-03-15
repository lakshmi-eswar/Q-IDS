import React, { useState, useRef } from 'react';
import { Card, Button, Badge, LoadingSpinner, ErrorMessage } from '../components/Common';
import { apiService } from '../services/api';
import { FileUp, Shield, AlertOctagon, CheckCircle2, Search } from 'lucide-react';
import clsx from 'clsx';

interface AnalysisResult {
    id: number;
    timestamp: string;
    source_ip: string;
    dest_ip: string;
    attack_type: string;
    severity: string;
    confidence: number;
    is_threat: boolean;
    threat_description?: string;
}

interface AnalysisSummary {
    success: boolean;
    filename: string;
    total_flows: number;
    threats_detected: number;
    results: AnalysisResult[];
    error?: string;
}

export const TrafficAnalysis: React.FC = () => {
    const [file, setFile] = useState<File | null>(null);
    const [analyzing, setAnalyzing] = useState(false);
    const [summary, setSummary] = useState<AnalysisSummary | null>(null);
    const [error, setError] = useState<string | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
            setError(null);
            setSummary(null);
        }
    };

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setFile(e.dataTransfer.files[0]);
            setError(null);
            setSummary(null);
        }
    };

    const startAnalysis = async () => {
        if (!file) return;

        setAnalyzing(true);
        setError(null);
        try {
            const response = await apiService.analyzeTraffic(file);
            if (response.data.success) {
                setSummary(response.data);
            } else {
                setError(response.data.error || 'Failed to analyze traffic file.');
            }
        } catch (err: any) {
            setError(err.response?.data?.error || 'An unexpected error occurred during analysis.');
        } finally {
            setAnalyzing(false);
        }
    };

    const getSeverityColor = (severity: string) => {
        const colors = {
            CRITICAL: 'text-critical',
            HIGH: 'text-high',
            MEDIUM: 'text-medium',
            LOW: 'text-low',
            NORMAL: 'text-low',
        };
        return colors[severity as keyof typeof colors] || 'text-slate-400';
    };

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-3xl font-bold">Network Traffic Analysis</h1>
                    <p className="text-slate-400 mt-1">Upload traffic logs (CSV, JSON, PCAP) for batch threat detection.</p>
                </div>
                {summary && (
                    <Button variant="secondary" onClick={() => { setSummary(null); setFile(null); }}>
                        Analyze Another File
                    </Button>
                )}
            </div>

            {!summary ? (
                <Card className="max-w-2xl mx-auto">
                    <div
                        className={clsx(
                            "border-2 border-dashed rounded-xl p-12 text-center transition-all cursor-pointer",
                            file ? "border-quantum bg-quantum/5" : "border-dark-border hover:border-slate-500 bg-dark-bg/50"
                        )}
                        onDragOver={handleDragOver}
                        onDrop={handleDrop}
                        onClick={() => fileInputRef.current?.click()}
                    >
                        <input
                            type="file"
                            ref={fileInputRef}
                            onChange={handleFileChange}
                            className="hidden"
                            accept=".csv,.json,.pcap,.pcapng,.txt"
                        />
                        <div className="flex flex-col items-center gap-4">
                            <div className={clsx(
                                "w-16 h-16 rounded-full flex items-center justify-center",
                                file ? "bg-quantum/20 text-quantum" : "bg-dark-border text-slate-500"
                            )}>
                                <FileUp className="w-8 h-8" />
                            </div>
                            <div>
                                <h3 className="text-lg font-semibold">
                                    {file ? file.name : "Click or drag traffic file to upload"}
                                </h3>
                                <p className="text-sm text-slate-500 mt-1">
                                    Supports CSV, JSON, and PCAP formats (Max 50MB)
                                </p>
                            </div>
                        </div>
                    </div>

                    {error && <div className="mt-4"><ErrorMessage message={error} /></div>}

                    <div className="mt-8 flex justify-center">
                        <Button
                            size="lg"
                            disabled={!file || analyzing}
                            loading={analyzing}
                            onClick={startAnalysis}
                            className="w-full sm:w-auto min-w-[200px]"
                        >
                            {analyzing ? "Analyzing Patterns..." : "Start Threat Analysis"}
                        </Button>
                    </div>
                </Card>
            ) : (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    {/* Summary Stats */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <Card className="bg-gradient-to-br from-dark-card to-slate-900 border-l-4 border-quantum">
                            <div className="flex items-center gap-4">
                                <div className="p-3 bg-quantum/10 rounded-lg text-quantum">
                                    <Search className="w-6 h-6" />
                                </div>
                                <div>
                                    <div className="text-slate-400 text-sm">Total Flows Analyzed</div>
                                    <div className="text-2xl font-bold">{summary.total_flows}</div>
                                </div>
                            </div>
                        </Card>

                        <Card className={clsx(
                            "bg-gradient-to-br from-dark-card to-slate-900 border-l-4",
                            summary.threats_detected > 0 ? "border-critical" : "border-low"
                        )}>
                            <div className="flex items-center gap-4">
                                <div className={clsx(
                                    "p-3 rounded-lg",
                                    summary.threats_detected > 0 ? "bg-critical/10 text-critical" : "bg-low/10 text-low"
                                )}>
                                    {summary.threats_detected > 0 ? <AlertOctagon className="w-6 h-6" /> : <CheckCircle2 className="w-6 h-6" />}
                                </div>
                                <div>
                                    <div className="text-slate-400 text-sm">Threats Detected</div>
                                    <div className="text-2xl font-bold">{summary.threats_detected}</div>
                                </div>
                            </div>
                        </Card>

                        <Card className="bg-gradient-to-br from-dark-card to-slate-900 border-l-4 border-blue-500">
                            <div className="flex items-center gap-4">
                                <div className="p-3 bg-blue-500/10 rounded-lg text-blue-500">
                                    <Shield className="w-6 h-6" />
                                </div>
                                <div>
                                    <div className="text-slate-400 text-sm">File Name</div>
                                    <div className="text-xl font-bold truncate max-w-[150px]">{summary.filename}</div>
                                </div>
                            </div>
                        </Card>
                    </div>

                    {/* Results Table */}
                    <Card title="Detailed Flow Analysis (Sorted by Threat Level)">
                        <div className="overflow-x-auto">
                            <table className="w-full text-sm">
                                <thead>
                                    <tr className="border-b border-dark-border text-slate-400">
                                        <th className="text-left py-3 px-4">#</th>
                                        <th className="text-left py-3 px-4">Source IP</th>
                                        <th className="text-left py-3 px-4">Destination IP</th>
                                        <th className="text-left py-3 px-4">Attack Type</th>
                                        <th className="text-left py-3 px-4">Severity</th>
                                        <th className="text-left py-3 px-4">Confidence</th>
                                        <th className="text-left py-3 px-4">Threat Description</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-dark-border">
                                    {summary.results.map((res) => (
                                        <tr key={res.id} className={clsx(
                                            "hover:bg-dark-border/30 transition-colors",
                                            res.is_threat && res.severity === "CRITICAL" ? "bg-critical/5" : "",
                                            res.is_threat && res.severity === "HIGH" ? "bg-high/5" : ""
                                        )}>
                                            <td className="py-3 px-4 text-slate-500">{res.id + 1}</td>
                                            <td className="py-3 px-4 font-mono text-xs">{res.source_ip}</td>
                                            <td className="py-3 px-4 font-mono text-xs">{res.dest_ip}</td>
                                            <td className="py-3 px-4">
                                                <span className={clsx(
                                                    "px-2 py-1 rounded text-xs font-bold uppercase",
                                                    res.is_threat ? "bg-critical/20 text-critical" : "bg-low/20 text-low"
                                                )}>
                                                    {res.attack_type}
                                                </span>
                                            </td>
                                            <td className={clsx("py-3 px-4 font-semibold", getSeverityColor(res.severity))}>
                                                {res.severity}
                                            </td>
                                            <td className="py-3 px-4">
                                                <div className="flex items-center gap-2">
                                                    <div className="flex-1 h-1.5 w-16 bg-dark-border rounded-full overflow-hidden">
                                                        <div
                                                            className={clsx(
                                                                "h-full rounded-full",
                                                                res.is_threat ? "bg-critical" : "bg-low"
                                                            )}
                                                            style={{ width: `${res.confidence * 100}%` }}
                                                        />
                                                    </div>
                                                    <span className="text-xs font-mono">{(res.confidence * 100).toFixed(1)}%</span>
                                                </div>
                                            </td>
                                            <td className="py-3 px-4 text-xs text-slate-400 max-w-xs">
                                                <div className="line-clamp-2 hover:line-clamp-none" title={res.threat_description}>
                                                    {res.threat_description || "Normal network traffic"}
                                                </div>
                                            </td>
                                        </tr>
                                    ))}
                                    {summary.total_flows > 100 && (
                                        <tr>
                                            <td colSpan={7} className="text-center py-4 text-slate-500 italic">
                                                Viewing first 100 of {summary.total_flows} results (sorted by threat level). View local export for full data.
                                            </td>
                                        </tr>
                                    )}
                                </tbody>
                            </table>
                        </div>
                    </Card>
                </div>
            )}
        </div>
    );
};
