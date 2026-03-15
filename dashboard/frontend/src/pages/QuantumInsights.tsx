import React, { useState } from 'react';
import { Card, LoadingSpinner, Button } from '../components/Common';
import { usePolling } from '../hooks/useApi';
import { apiService } from '../services/api';
import { HeatmapMatrix, AccuracyComparison } from '../components/Charts';

export const QuantumInsightsPage: React.FC = () => {
  const { data: quantumInsights, loading } = usePolling(
    () => apiService.getQuantumInsights(),
    5000
  );
  const { data: comparison } = usePolling(
    () => apiService.getQuantumVsClassicalComparison(),
    5000
  );

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold mb-2">Quantum Model Insights</h1>
        <p className="text-slate-400">
          Understand the quantum-enhanced detection mechanisms and how they improve intrusion detection accuracy
        </p>
      </div>

      {/* Quantum Architecture Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-quantum/20 to-purple-900/10">
          <div className="text-slate-400 text-sm font-medium">Qubit Count</div>
          <div className="text-3xl font-bold mt-2 text-quantum">
            {quantumInsights?.qubit_count || '--'}
          </div>
          <div className="text-xs text-slate-500 mt-2">qubits in circuit</div>
        </Card>

        <Card className="bg-gradient-to-br from-purple-600/20 to-purple-900/10">
          <div className="text-slate-400 text-sm font-medium">Circuit Depth</div>
          <div className="text-3xl font-bold mt-2 text-purple-400">
            {quantumInsights?.circuit_depth || '--'}
          </div>
          <div className="text-xs text-slate-500 mt-2">gates in circuit</div>
        </Card>

        <Card className="bg-gradient-to-br from-blue-600/20 to-blue-900/10">
          <div className="text-slate-400 text-sm font-medium">Encoding Method</div>
          <div className="text-lg font-bold mt-2 text-blue-400 break-words">
            {quantumInsights?.encoding_method || '--'}
          </div>
          <div className="text-xs text-slate-500 mt-2">feature encoding</div>
        </Card>

        <Card className="bg-gradient-to-br from-cyan-600/20 to-cyan-900/10">
          <div className="text-slate-400 text-sm font-medium">Kernel Type</div>
          <div className="text-lg font-bold mt-2 text-cyan-400">
            {quantumInsights?.kernel_type || '--'}
          </div>
          <div className="text-xs text-slate-500 mt-2">kernel function</div>
        </Card>
      </div>

      {/* Quantum vs Classical Comparison */}
      <Card title="Quantum vs Classical Performance">
        {comparison ? (
          <div className="space-y-6">
            <AccuracyComparison
              classical={comparison.classical_accuracy || 0.85}
              quantum={comparison.quantum_accuracy || 0.95}
            />
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-dark-border">
              <div>
                <h4 className="text-slate-400 text-sm font-medium mb-2">F1-Score Improvement</h4>
                <div className="text-2xl font-bold text-low">
                  +{((comparison.quantum_f1 - comparison.classical_f1) * 100).toFixed(1)}%
                </div>
              </div>
              <div>
                <h4 className="text-slate-400 text-sm font-medium mb-2">Detection Speed</h4>
                <div className="text-2xl font-bold text-quantum">
                  {comparison.quantum_inference_time?.toFixed(2)}ms
                </div>
                <div className="text-xs text-slate-500">quantum inference</div>
              </div>
              <div>
                <h4 className="text-slate-400 text-sm font-medium mb-2">Advantage</h4>
                <div className="text-2xl font-bold text-high">
                  {comparison.quantum_advantage ? '✓ Quantum' : '✗ Classical'}
                </div>
              </div>
            </div>
          </div>
        ) : (
          <LoadingSpinner />
        )}
      </Card>

      {/* Quantum Kernel Matrix */}
      {quantumInsights?.kernel_matrix && (
        <Card title="Quantum Kernel Similarity Matrix">
          <div className="text-sm text-slate-400 mb-4">
            Shows fidelity between feature vectors using quantum kernel: K(x_i, x_j) = |⟨φ(x_i)|φ(x_j)⟩|²
          </div>
          <div className="overflow-auto">
            <HeatmapMatrix
              data={quantumInsights.kernel_matrix}
              labels={['F1', 'F2', 'F3', 'F4', 'F5']}
            />
          </div>
        </Card>
      )}

      {/* Feature Importance */}
      {quantumInsights?.feature_importance && (
        <Card title="Quantum Feature Importance">
          <div className="space-y-3">
            {Object.entries(quantumInsights.feature_importance)
              .sort(([, a], [, b]) => (b as number) - (a as number))
              .slice(0, 10)
              .map(([feature, importance], idx) => (
                <div key={feature} className="flex items-center gap-4">
                  <div className="text-sm text-slate-400 w-24">{feature}</div>
                  <div className="flex-1 bg-dark-border h-6 rounded overflow-hidden">
                    <div
                      className="bg-gradient-to-r from-quantum to-purple-500 h-full transition-all"
                      style={{ width: `${(importance as number) * 100}%` }}
                    ></div>
                  </div>
                  <div className="text-sm font-bold text-quantum w-12 text-right">
                    {((importance as number) * 100).toFixed(1)}%
                  </div>
                </div>
              ))}
          </div>
        </Card>
      )}

      {/* Quantum Circuit Explanation */}
      <Card title="Quantum Circuit Architecture">
        <div className="space-y-4">
          <div className="bg-dark-bg p-4 rounded border border-dark-border font-mono text-xs text-slate-400 overflow-auto max-h-64">
            {`
    Quantum Circuit for Angle Encoding
    ─────────────────────────────────────
    
    Input: Network traffic features (x₁, x₂, ..., xₙ)
    
    Layer 1: Feature Encoding (R_Y rotations)
    │
    ├─ q₀: R_Y(π·x₁) ──┤
    ├─ q₁: R_Y(π·x₂) ──┤
    ├─ q₂: R_Y(π·x₃) ──┤
    └─ q₃: R_Y(π·x₄) ──┤
    
    Layer 2: Entanglement
    │
    ├─ CNOT(q₀, q₁) ──┤
    ├─ CNOT(q₁, q₂) ──┤
    └─ CNOT(q₂, q₃) ──┤
    
    Output: Quantum state |ψ(x)⟩
    
    Kernel Computation:
    K(x_i, x_j) = |⟨ψ(x_i)|ψ(x_j)⟩|²
            `}
          </div>
          <div className="text-sm text-slate-400 space-y-2">
            <p>
              <span className="font-semibold text-slate-300">Angle Encoding:</span> Features are encoded as rotation angles in the quantum circuit, allowing non-linear feature transformation
            </p>
            <p>
              <span className="font-semibold text-slate-300">Entanglement:</span> CNOT gates create quantum correlations between qubits, enabling the quantum advantage
            </p>
            <p>
              <span className="font-semibold text-slate-300">Fidelity Kernel:</span> Kernel values represent quantum state overlap, distinguishing normal vs malicious traffic patterns
            </p>
          </div>
        </div>
      </Card>

      {/* Educational Info */}
      <Card title="Why Quantum Helps Intrusion Detection">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-3">
            <h4 className="font-semibold text-quantum text-sm">Quantum Advantages</h4>
            <ul className="space-y-2 text-sm text-slate-300">
              <li>✓ Exponential feature space exploration</li>
              <li>✓ Non-linear separation of attack patterns</li>
              <li>✓ Quantum kernel advantage for high-dimensional data</li>
              <li>✓ Reduced model complexity vs classical methods</li>
            </ul>
          </div>
          <div className="space-y-3">
            <h4 className="font-semibold text-blue-400 text-sm">Current Approach</h4>
            <ul className="space-y-2 text-sm text-slate-300">
              <li>→ NISQ-era quantum processor (16 qubits max)</li>
              <li>→ Fidelity-based quantum kernel SVM</li>
              <li>→ Simulated on Qiskit-Aer (AerSimulator)</li>
              <li>→ Hybrid with classical fallback models</li>
            </ul>
          </div>
        </div>
      </Card>
    </div>
  );
};
