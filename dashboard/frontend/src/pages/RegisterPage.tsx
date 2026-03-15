import React, { useState } from 'react';
import { Zap, Mail, User, Building, Shield, Activity, ArrowLeft, CheckCircle } from 'lucide-react';
import clsx from 'clsx';
import { apiService } from '../services/api';

interface RegisterPageProps {
  onBack: () => void;
  onSuccess: () => void;
}

type RegisterStep = 'form' | 'success';

export const RegisterPage: React.FC<RegisterPageProps> = ({ onBack, onSuccess }) => {
  const [step, setStep] = useState<RegisterStep>('form');
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');
  const [organization, setOrganization] = useState('');
  const [role, setRole] = useState<'admin' | 'analyst'>('analyst');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const response = await apiService.register({
        email,
        name,
        role,
        organization: organization || undefined,
      });

      if (response.data.success) {
        setStep('success');
        
        // Redirect to login after a brief delay
        setTimeout(() => {
          onSuccess();
        }, 3000);
      } else {
        setError(response.data.error || 'Registration failed');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark-bg flex items-center justify-center p-4">
      {/* Background effects */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-quantum/10 rounded-full blur-3xl"></div>
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-600/10 rounded-full blur-3xl"></div>
      </div>

      <div className="relative w-full max-w-md">
        {/* Logo and Title */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-quantum to-purple-600 mb-4">
            <Zap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-white">Q-IDS</h1>
          <p className="text-slate-400 mt-2">Quantum-Enhanced Intrusion Detection System</p>
        </div>

        {/* Registration Card */}
        <div className="bg-dark-card border border-dark-border rounded-2xl p-8 shadow-2xl">
          {/* Success State */}
          {step === 'success' && (
            <div className="text-center py-8">
              <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-low/20 text-low mb-4">
                <CheckCircle className="w-8 h-8" />
              </div>
              <h2 className="text-xl font-semibold text-white mb-2">Registration Successful!</h2>
              <p className="text-slate-400 mb-4">
                Your account has been created. Check your email for a welcome message.
              </p>
              <p className="text-quantum text-sm">Redirecting to login...</p>
            </div>
          )}

          {/* Registration Form */}
          {step === 'form' && (
            <>
              <div className="text-center mb-6">
                <h2 className="text-xl font-semibold text-white">Create Account</h2>
                <p className="text-slate-400 text-sm mt-1">Register to access the security dashboard</p>
              </div>

              <form onSubmit={handleSubmit} className="space-y-4">
                {/* Name Input */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Full Name
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <User className="h-5 w-5 text-slate-500" />
                    </div>
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      className={clsx(
                        "w-full pl-10 pr-4 py-3 bg-dark-bg border rounded-lg text-white placeholder-slate-500",
                        "focus:outline-none focus:ring-2 focus:ring-quantum focus:border-transparent",
                        "transition-all duration-200 border-dark-border"
                      )}
                      placeholder="John Doe"
                      required
                    />
                  </div>
                </div>

                {/* Email Input */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Email Address
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <Mail className="h-5 w-5 text-slate-500" />
                    </div>
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className={clsx(
                        "w-full pl-10 pr-4 py-3 bg-dark-bg border rounded-lg text-white placeholder-slate-500",
                        "focus:outline-none focus:ring-2 focus:ring-quantum focus:border-transparent",
                        "transition-all duration-200 border-dark-border"
                      )}
                      placeholder="you@example.com"
                      required
                    />
                  </div>
                </div>

                {/* Organization Input */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Organization <span className="text-slate-500">(Optional)</span>
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <Building className="h-5 w-5 text-slate-500" />
                    </div>
                    <input
                      type="text"
                      value={organization}
                      onChange={(e) => setOrganization(e.target.value)}
                      className={clsx(
                        "w-full pl-10 pr-4 py-3 bg-dark-bg border rounded-lg text-white placeholder-slate-500",
                        "focus:outline-none focus:ring-2 focus:ring-quantum focus:border-transparent",
                        "transition-all duration-200 border-dark-border"
                      )}
                      placeholder="Acme Corp"
                    />
                  </div>
                </div>

                {/* Role Selection */}
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Role
                  </label>
                  <div className="grid grid-cols-2 gap-3">
                    <button
                      type="button"
                      onClick={() => setRole('analyst')}
                      className={clsx(
                        "flex items-center justify-center gap-2 px-4 py-3 rounded-lg border transition-all duration-200",
                        role === 'analyst'
                          ? "bg-quantum/20 border-quantum text-quantum"
                          : "bg-dark-bg border-dark-border text-slate-400 hover:border-slate-500"
                      )}
                    >
                      <Activity className="w-5 h-5" />
                      <span className="font-medium">Analyst</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setRole('admin')}
                      className={clsx(
                        "flex items-center justify-center gap-2 px-4 py-3 rounded-lg border transition-all duration-200",
                        role === 'admin'
                          ? "bg-quantum/20 border-quantum text-quantum"
                          : "bg-dark-bg border-dark-border text-slate-400 hover:border-slate-500"
                      )}
                    >
                      <Shield className="w-5 h-5" />
                      <span className="font-medium">Admin</span>
                    </button>
                  </div>
                  <p className="text-slate-500 text-xs mt-2">
                    {role === 'admin' 
                      ? 'Full access including user management and system configuration'
                      : 'Access to monitoring, analysis, and alert management'}
                  </p>
                </div>

                {/* Error Message */}
                {error && (
                  <div className="bg-critical/10 border border-critical/30 text-critical px-4 py-3 rounded-lg text-sm">
                    {error}
                  </div>
                )}

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isLoading || !email || !name}
                  className={clsx(
                    "w-full py-3 px-4 rounded-lg font-semibold text-white",
                    "bg-gradient-to-r from-quantum to-purple-600",
                    "hover:from-quantum/90 hover:to-purple-600/90",
                    "focus:outline-none focus:ring-2 focus:ring-quantum focus:ring-offset-2 focus:ring-offset-dark-bg",
                    "transition-all duration-200",
                    "disabled:opacity-50 disabled:cursor-not-allowed",
                    "flex items-center justify-center gap-2"
                  )}
                >
                  {isLoading ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                      <span>Creating Account...</span>
                    </>
                  ) : (
                    <>
                      <Shield className="w-5 h-5" />
                      <span>Create Account</span>
                    </>
                  )}
                </button>
              </form>

              {/* Back to Login Link */}
              <button
                onClick={onBack}
                className="w-full mt-6 flex items-center justify-center gap-2 text-slate-400 hover:text-white transition-colors"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Back to Login</span>
              </button>
            </>
          )}
        </div>

        {/* Footer */}
        <p className="text-center text-slate-500 text-sm mt-6">
          By registering, you'll receive security alerts via email
        </p>
      </div>
    </div>
  );
};

export default RegisterPage;
