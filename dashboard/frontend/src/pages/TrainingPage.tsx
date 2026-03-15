import React, { useState } from 'react';
import { Card, Button, LoadingSpinner, Alert } from '../components/Common';
import { usePolling } from '../hooks/useApi';
import { apiService } from '../services/api';

export const TrainingPage: React.FC = () => {
  const [trainingConfig, setTrainingConfig] = useState({
    dataset: 'synthetic',
    use_quantum: true,
    feature_selection: 'quantum_inspired',
    test_size: 0.2,
    random_state: 42,
    epochs: 100,
  });
  const [isTraining, setIsTraining] = useState(false);
  const [trainingOutput, setTrainingOutput] = useState<string>('');
  const { data: modelStatus } = usePolling(
    () => apiService.getModelStatus(),
    3000
  );

  const handleConfigChange = (key: string, value: any) => {
    setTrainingConfig(prev => ({ ...prev, [key]: value }));
  };

  const handleTrain = async () => {
    setIsTraining(true);
    setTrainingOutput('Starting training...\n');
    try {
      const response = await apiService.trainModel(trainingConfig);
      setTrainingOutput(prev => prev + response.data.output);
    } catch (error: any) {
      setTrainingOutput(prev => prev + `\nError: ${error.message}`);
    } finally {
      setIsTraining(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold mb-2">Model Training & Experimentation</h1>
        <p className="text-slate-400">
          Configure, train, and evaluate quantum and classical models
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Training Configuration */}
        <Card title="Training Configuration" className="lg:col-span-1">
          <div className="space-y-4">
            <div>
              <label className="text-sm text-slate-400 font-medium">Dataset</label>
              <select
                value={trainingConfig.dataset}
                onChange={(e) => handleConfigChange('dataset', e.target.value)}
                className="w-full mt-2 px-3 py-2 bg-dark-bg border border-dark-border rounded text-white focus:outline-none focus:border-quantum"
              >
                <option value="synthetic">Synthetic</option>
                <option value="nsl_kdd">NSL-KDD</option>
                <option value="cic_ids2017">CIC-IDS2017</option>
              </select>
            </div>

            <div className="space-y-2">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={trainingConfig.use_quantum}
                  onChange={(e) => handleConfigChange('use_quantum', e.target.checked)}
                  className="w-4 h-4"
                />
                <span className="text-sm text-slate-300">Use Quantum Model</span>
              </label>
            </div>

            <div>
              <label className="text-sm text-slate-400 font-medium">Feature Selection</label>
              <select
                value={trainingConfig.feature_selection}
                onChange={(e) => handleConfigChange('feature_selection', e.target.value)}
                className="w-full mt-2 px-3 py-2 bg-dark-bg border border-dark-border rounded text-white focus:outline-none focus:border-quantum"
              >
                <option value="classical">Classical</option>
                <option value="quantum_inspired">Quantum-Inspired</option>
                <option value="pca">PCA</option>
              </select>
            </div>

            <div>
              <label className="text-sm text-slate-400 font-medium">Test Size</label>
              <input
                type="number"
                min="0.1"
                max="0.5"
                step="0.05"
                value={trainingConfig.test_size}
                onChange={(e) => handleConfigChange('test_size', parseFloat(e.target.value))}
                className="w-full mt-2 px-3 py-2 bg-dark-bg border border-dark-border rounded text-white focus:outline-none focus:border-quantum"
              />
            </div>

            <div>
              <label className="text-sm text-slate-400 font-medium">Epochs</label>
              <input
                type="number"
                min="10"
                max="500"
                value={trainingConfig.epochs}
                onChange={(e) => handleConfigChange('epochs', parseInt(e.target.value))}
                className="w-full mt-2 px-3 py-2 bg-dark-bg border border-dark-border rounded text-white focus:outline-none focus:border-quantum"
              />
            </div>

            <Button
              onClick={handleTrain}
              loading={isTraining}
              disabled={isTraining}
              className="w-full"
            >
              🚀 Start Training
            </Button>
          </div>
        </Card>

        {/* Current Model Status */}
        <Card title="Current Model Status" className="lg:col-span-2">
          {modelStatus ? (
            <div className="space-y-4">
              <Alert
                type="info"
                title="Active Model"
                message={`${modelStatus.model_type} - ${modelStatus.active_model}`}
              />

              <div className="grid grid-cols-2 gap-4">
                <div className="bg-dark-bg p-3 rounded border border-dark-border">
                  <div className="text-xs text-slate-400">Accuracy</div>
                  <div className="text-xl font-bold text-low mt-1">
                    {(modelStatus.accuracy * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="bg-dark-bg p-3 rounded border border-dark-border">
                  <div className="text-xs text-slate-400">Precision</div>
                  <div className="text-xl font-bold text-low mt-1">
                    {(modelStatus.precision * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="bg-dark-bg p-3 rounded border border-dark-border">
                  <div className="text-xs text-slate-400">Recall</div>
                  <div className="text-xl font-bold text-quantum mt-1">
                    {(modelStatus.recall * 100).toFixed(2)}%
                  </div>
                </div>
                <div className="bg-dark-bg p-3 rounded border border-dark-border">
                  <div className="text-xs text-slate-400">F1-Score</div>
                  <div className="text-xl font-bold text-quantum mt-1">
                    {(modelStatus.f1_score * 100).toFixed(2)}%
                  </div>
                </div>
              </div>

              <div className="text-xs text-slate-500 pt-4 border-t border-dark-border">
                Last Updated: {new Date(modelStatus.last_updated).toLocaleString()}
              </div>
            </div>
          ) : (
            <LoadingSpinner />
          )}
        </Card>
      </div>

      {/* Training Output */}
      <Card title="Training Output & Progress">
        <div className="bg-dark-bg p-4 rounded border border-dark-border font-mono text-xs text-slate-300 max-h-96 overflow-auto">
          {trainingOutput || 'Training output will appear here...'}
        </div>
      </Card>

      {/* Advanced Options */}
      <Card title="Advanced Training Options">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <h4 className="font-semibold text-slate-300">Quantum Specific</h4>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" defaultChecked className="w-4 h-4" />
              <span className="text-sm text-slate-300">Enable Quantum Kernel</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" className="w-4 h-4" />
              <span className="text-sm text-slate-300">Apply Noise Mitigation</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" className="w-4 h-4" />
              <span className="text-sm text-slate-300">Use Quantum Feature Selection</span>
            </label>
          </div>

          <div className="space-y-4">
            <h4 className="font-semibold text-slate-300">Classical Comparison</h4>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" defaultChecked className="w-4 h-4" />
              <span className="text-sm text-slate-300">Train Classical SVM</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" defaultChecked className="w-4 h-4" />
              <span className="text-sm text-slate-300">Train Random Forest</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" className="w-4 h-4" />
              <span className="text-sm text-slate-300">Generate Comparison Report</span>
            </label>
          </div>
        </div>
      </Card>

      {/* Performance Tips */}
      <Card title="Training Tips">
        <ul className="space-y-2 text-sm text-slate-300">
          <li>
            <span className="font-semibold text-quantum">→ Quantum models</span> perform best on high-dimensional, non-linearly separable data
          </li>
          <li>
            <span className="font-semibold text-quantum">→ Feature selection</span> can reduce training time by 50% with minimal accuracy loss
          </li>
          <li>
            <span className="font-semibold text-quantum">→ Dataset size</span> of 1000+ samples recommended for stable quantum kernel estimation
          </li>
          <li>
            <span className="font-semibold text-quantum">→ Cross-validation</span> helps prevent overfitting on small security datasets
          </li>
        </ul>
      </Card>
    </div>
  );
};
