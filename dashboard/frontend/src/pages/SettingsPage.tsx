import React, { useState, useEffect } from 'react';
import { Card, Button, Badge, LoadingSpinner, ErrorMessage } from '../components/Common';
import { apiService } from '../services/api';
import { Settings, Mail, Shield, CheckCircle2, AlertTriangle, Eye, EyeOff } from 'lucide-react';

interface EmailConfig {
  smtp_host: string;
  smtp_port: number;
  smtp_user: string;
  smtp_password: string;
  sender_name: string;
  sender_email: string;
  test_mode: boolean;
}

interface EmailStatus {
  test_mode: boolean;
  configured: boolean;
  smtp_host: string;
}

export const SettingsPage: React.FC = () => {
  const [emailStatus, setEmailStatus] = useState<EmailStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [testing, setTesting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  
  const [config, setConfig] = useState<EmailConfig>({
    smtp_host: 'smtp.gmail.com',
    smtp_port: 587,
    smtp_user: '',
    smtp_password: '',
    sender_name: 'Q-IDS Security System',
    sender_email: '',
    test_mode: false
  });

  const [testEmail, setTestEmail] = useState('');

  useEffect(() => {
    loadEmailStatus();
  }, []);

  const loadEmailStatus = async () => {
    try {
      const response = await apiService.getEmailStatus();
      setEmailStatus(response.data);
      if (response.data.smtp_host) {
        setConfig(prev => ({ ...prev, smtp_host: response.data.smtp_host }));
      }
    } catch (err) {
      console.error('Failed to load email status:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveConfig = async () => {
    setError(null);
    setSuccess(null);
    
    if (!config.smtp_user || !config.smtp_password || !config.sender_email) {
      setError('Please fill in all required fields');
      return;
    }

    setSaving(true);
    try {
      const response = await apiService.configureEmail(config);
      if (response.data.success) {
        setSuccess('Email configuration saved successfully!');
        loadEmailStatus();
      } else {
        setError(response.data.error || 'Failed to save configuration');
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to save configuration');
    } finally {
      setSaving(false);
    }
  };

  const handleTestEmail = async () => {
    setError(null);
    setSuccess(null);
    
    if (!testEmail) {
      setError('Please enter a test email address');
      return;
    }

    setTesting(true);
    try {
      const response = await apiService.testEmail(testEmail);
      if (response.data.success) {
        setSuccess(`Test email sent to ${testEmail}!`);
      } else {
        setError(response.data.error || 'Failed to send test email');
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to send test email');
    } finally {
      setTesting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <Settings className="w-8 h-8 text-cyan-400" />
          Settings
        </h1>
        <p className="text-slate-400 mt-1">Configure system settings and email notifications</p>
      </div>

      {/* Email Status Card */}
      <Card>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <Mail className="w-6 h-6 text-cyan-400" />
            <h2 className="text-xl font-semibold">Email Configuration</h2>
          </div>
          <Badge 
            severity={emailStatus?.configured && !emailStatus?.test_mode ? 'LOW' : emailStatus?.test_mode ? 'MEDIUM' : 'HIGH'}
          >
            {emailStatus?.configured && !emailStatus?.test_mode 
              ? 'Active' 
              : emailStatus?.test_mode 
                ? 'Test Mode' 
                : 'Not Configured'}
          </Badge>
        </div>

        {emailStatus?.test_mode && (
          <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-4 mb-6">
            <div className="flex items-start gap-3">
              <AlertTriangle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-amber-200 font-medium">Test Mode Active</p>
                <p className="text-amber-200/70 text-sm mt-1">
                  Emails are being logged instead of sent. Configure SMTP settings below to enable real emails.
                </p>
              </div>
            </div>
          </div>
        )}

        {error && <ErrorMessage message={error} />}
        
        {success && (
          <div className="bg-green-500/10 border border-green-500/30 rounded-lg p-4 mb-6">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-5 h-5 text-green-400" />
              <p className="text-green-200">{success}</p>
            </div>
          </div>
        )}

        <div className="space-y-6">
          {/* Gmail Instructions */}
          <div className="bg-slate-800/50 rounded-lg p-4 border border-slate-700">
            <h3 className="font-medium text-cyan-400 mb-2">📧 Gmail Setup Instructions</h3>
            <ol className="text-sm text-slate-300 space-y-2 list-decimal list-inside">
              <li>Go to <a href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener noreferrer" className="text-cyan-400 hover:underline">Google App Passwords</a></li>
              <li>Sign in with your Google account</li>
              <li>Select "Mail" as the app and "Windows Computer" as the device</li>
              <li>Click "Generate" and copy the 16-character password</li>
              <li>Use that password below (NOT your regular Gmail password)</li>
            </ol>
          </div>

          {/* SMTP Settings */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">SMTP Host</label>
              <input
                type="text"
                value={config.smtp_host}
                onChange={(e) => setConfig({ ...config, smtp_host: e.target.value })}
                className="w-full px-4 py-2 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
                placeholder="smtp.gmail.com"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">SMTP Port</label>
              <input
                type="number"
                value={config.smtp_port}
                onChange={(e) => setConfig({ ...config, smtp_port: parseInt(e.target.value) || 587 })}
                className="w-full px-4 py-2 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
                placeholder="587"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Gmail Address <span className="text-red-400">*</span>
              </label>
              <input
                type="email"
                value={config.smtp_user}
                onChange={(e) => setConfig({ ...config, smtp_user: e.target.value, sender_email: e.target.value })}
                className="w-full px-4 py-2 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
                placeholder="your.email@gmail.com"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                App Password <span className="text-red-400">*</span>
              </label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={config.smtp_password}
                  onChange={(e) => setConfig({ ...config, smtp_password: e.target.value })}
                  className="w-full px-4 py-2 pr-10 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
                  placeholder="xxxx xxxx xxxx xxxx"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Sender Display Name</label>
            <input
              type="text"
              value={config.sender_name}
              onChange={(e) => setConfig({ ...config, sender_name: e.target.value })}
              className="w-full px-4 py-2 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
              placeholder="Q-IDS Security System"
            />
          </div>

          <div className="flex items-center gap-3">
            <input
              type="checkbox"
              id="testMode"
              checked={config.test_mode}
              onChange={(e) => setConfig({ ...config, test_mode: e.target.checked })}
              className="w-4 h-4 rounded border-slate-600 bg-slate-800 text-cyan-500 focus:ring-cyan-500"
            />
            <label htmlFor="testMode" className="text-sm text-slate-300">
              Test Mode (log emails instead of sending)
            </label>
          </div>

          <div className="flex gap-3">
            <Button onClick={handleSaveConfig} disabled={saving}>
              {saving ? <LoadingSpinner size="sm" /> : <Shield className="w-4 h-4" />}
              {saving ? 'Saving...' : 'Save Configuration'}
            </Button>
          </div>
        </div>

        {/* Test Email Section */}
        <div className="mt-8 pt-6 border-t border-slate-700">
          <h3 className="text-lg font-medium mb-4">Test Email Configuration</h3>
          <div className="flex gap-3">
            <input
              type="email"
              value={testEmail}
              onChange={(e) => setTestEmail(e.target.value)}
              className="flex-1 px-4 py-2 bg-slate-800 border border-slate-600 rounded-lg text-white focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 outline-none"
              placeholder="Enter email to send test"
            />
            <Button variant="secondary" onClick={handleTestEmail} disabled={testing}>
              {testing ? <LoadingSpinner size="sm" /> : <Mail className="w-4 h-4" />}
              {testing ? 'Sending...' : 'Send Test'}
            </Button>
          </div>
        </div>
      </Card>

      {/* Security Info */}
      <Card>
        <div className="flex items-center gap-3 mb-4">
          <Shield className="w-6 h-6 text-purple-400" />
          <h2 className="text-xl font-semibold">Security Information</h2>
        </div>
        <div className="space-y-3 text-sm text-slate-300">
          <p>• OTP codes expire after <strong>10 minutes</strong></p>
          <p>• Maximum <strong>3 OTP attempts</strong> before code invalidation</p>
          <p>• Alert emails are sent for <strong>CRITICAL</strong> and <strong>HIGH</strong> severity threats</p>
          <p>• All credentials are stored locally and never transmitted externally</p>
        </div>
      </Card>
    </div>
  );
};

export default SettingsPage;
