import axios from 'axios';

const API_BASE_URL = '/api';

export interface Alert {
  id: string;
  timestamp: string;
  source_ip: string;
  dest_ip: string;
  attack_type: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  confidence: number;
  packet_details: string;
}

export interface TrafficMetrics {
  total_packets: number;
  malicious_packets: number;
  normal_packets: number;
  protocol_distribution: Record<string, number>;
  alerts_count: Record<string, number>;
}

export interface ModelStatus {
  active_model: string;
  model_type: 'CLASSICAL' | 'QUANTUM';
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  last_updated: string;
}

export interface QuantumInsights {
  qubit_count: number;
  circuit_depth: number;
  encoding_method: string;
  kernel_type: string;
  kernel_matrix?: number[][];
  feature_importance?: Record<string, number>;
}

// Auth interfaces
export interface User {
  id: number;
  email: string;
  name: string;
  role: 'admin' | 'analyst';
  organization?: string;
  alert_notifications: boolean;
}

export interface AuthResponse {
  success: boolean;
  message?: string;
  token?: string;
  user?: User;
  error?: string;
  needs_registration?: boolean;
  email_masked?: string;
  test_mode?: boolean;
  otp_code?: string; // Only in test mode
}

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  }
});

// Add auth token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('qids_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const apiService = {
  // Authentication endpoints
  register: (data: { email: string; name: string; role?: string; organization?: string }) =>
    apiClient.post<AuthResponse>('/auth/register', data),
  
  requestOTP: (email: string) =>
    apiClient.post<AuthResponse>('/auth/request-otp', { email }),
  
  verifyOTP: (email: string, otp_code: string) =>
    apiClient.post<AuthResponse>('/auth/verify-otp', { email, otp_code }),
  
  validateToken: () =>
    apiClient.get<AuthResponse>('/auth/validate'),
  
  logout: () =>
    apiClient.post('/auth/logout'),
  
  getAllUsers: () =>
    apiClient.get<{ success: boolean; users: User[] }>('/auth/users'),
  
  updateNotifications: (userId: number, enabled: boolean) =>
    apiClient.put(`/auth/notifications/${userId}?enabled=${enabled}`),
  
  // Email configuration
  getEmailStatus: () =>
    apiClient.get('/email/status'),
  
  configureEmail: (config: any) =>
    apiClient.post('/email/configure', config),
  
  testEmail: (email: string) =>
    apiClient.post(`/email/test?email=${encodeURIComponent(email)}`),

  // Traffic endpoints
  getTrafficMetrics: () => apiClient.get<TrafficMetrics>('/traffic/metrics'),
  getLiveTraffic: () => apiClient.get('/traffic/live'),
  getTrafficFlows: (limit: number = 100) => 
    apiClient.get(`/traffic/flows?limit=${limit}`),

  // Alert endpoints
  getAlerts: (limit: number = 100) => 
    apiClient.get<Alert[]>(`/alerts?limit=${limit}`),
  getAlertStats: () => apiClient.get('/alerts/stats'),
  markAlertAsFalsePositive: (alertId: string) => 
    apiClient.post(`/alerts/${alertId}/false-positive`),
  exportAlerts: (format: 'csv' | 'json' = 'csv') => 
    apiClient.get(`/alerts/export?format=${format}`),

  // Model endpoints
  getModelStatus: () => apiClient.get<ModelStatus>('/model/status'),
  switchModel: (modelName: string) => 
    apiClient.post('/model/switch', { model_name: modelName }),
  trainModel: (config: any) => 
    apiClient.post('/model/train', config),
  getModelMetrics: () => apiClient.get('/model/metrics'),

  // Quantum insights
  getQuantumInsights: () => apiClient.get<QuantumInsights>('/quantum/insights'),
  getQuantumKernelMatrix: () => apiClient.get('/quantum/kernel-matrix'),
  getQuantumVsClassicalComparison: () => 
    apiClient.get('/quantum/comparison'),

  // System status
  getSystemHealth: () => apiClient.get('/system/health'),
  resetDashboard: () => apiClient.post('/reset'),

  // Live capture endpoints
  getCaptureInterfaces: () => apiClient.get('/capture/interfaces'),
  startCapture: (iface?: string) => 
    apiClient.post('/capture/start', iface ? { interface: iface } : {}),
  stopCapture: () => apiClient.post('/capture/stop'),
  getCaptureStatus: () => apiClient.get('/capture/status'),
  getCaptureFlows: (limit: number = 50) => 
    apiClient.get(`/capture/flows?limit=${limit}`),
  resetCapture: () => apiClient.post('/capture/reset'),

  // Traffic analysis
  analyzeTraffic: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiClient.post('/traffic/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  // Chatbot endpoints
  sendChatMessage: (message: string) =>
    apiClient.post<{
      response: string;
      intent: string;
      keywords: string[];
      timestamp: string;
    }>('/chatbot/chat', { message }),
  
  getChatHistory: (limit: number = 20) =>
    apiClient.get<{
      success: boolean;
      history: Array<{
        role: 'user' | 'assistant';
        content: string;
        timestamp: string;
      }>;
    }>(`/chatbot/history?limit=${limit}`),
  
  clearChatHistory: () =>
    apiClient.delete('/chatbot/history'),
  
  getChatSuggestions: () =>
    apiClient.get<{
      success: boolean;
      suggestions: string[];
    }>('/chatbot/suggestions'),
  
  getChatbotStatus: () =>
    apiClient.get<{
      success: boolean;
      ai_enabled: boolean;
      model: string | null;
      deepseek_installed: boolean;
      api_key_configured: boolean;
    }>('/chatbot/status'),
  
  configureChatbot: (api_key: string, model: string = 'deepseek-chat') =>
    apiClient.post('/chatbot/configure', { api_key, model }),
};

export default apiService;
