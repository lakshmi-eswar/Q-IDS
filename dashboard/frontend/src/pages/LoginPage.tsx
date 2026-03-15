import React, { useState } from 'react';
import { Zap, Mail, KeyRound, Shield, ArrowRight, ArrowLeft, CheckCircle, UserPlus } from 'lucide-react';
import clsx from 'clsx';
import { apiService, User } from '../services/api';

export type UserRole = 'admin' | 'analyst';

interface LoginPageProps {
  onLogin: (user: User, token: string) => void;
  onRegisterClick: () => void;
}

type LoginStep = 'email' | 'otp' | 'success';

export const LoginPage: React.FC<LoginPageProps> = ({ onLogin, onRegisterClick }) => {
  const [step, setStep] = useState<LoginStep>('email');
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [emailMasked, setEmailMasked] = useState('');
  const [testModeOtp, setTestModeOtp] = useState<string | null>(null);
  const [emailFailed, setEmailFailed] = useState(false);

  const handleRequestOTP = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const response = await apiService.requestOTP(email);
      
      if (response.data.success) {
        setEmailMasked(response.data.email_masked || email);
        setStep('otp');
        
        // In test mode, show the OTP for development
        if (response.data.test_mode && response.data.otp_code) {
          setTestModeOtp(response.data.otp_code);
        }
        
        // Email delivery failed - show OTP on screen
        if (response.data.email_failed && response.data.otp_code) {
          setEmailFailed(true);
          setTestModeOtp(response.data.otp_code);
        }
      } else {
        setError(response.data.error || 'Failed to send verification code');
        
        // If user needs to register
        if (response.data.needs_registration) {
          setError('No account found. Please register first.');
        }
      }
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Failed to send verification code';
      setError(errorMsg);
      
      if (err.response?.status === 404) {
        setError('No account found with this email. Please register first.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleVerifyOTP = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const response = await apiService.verifyOTP(email, otp);
      
      if (response.data.success && response.data.token && response.data.user) {
        setStep('success');
        
        // Store token
        localStorage.setItem('qids_token', response.data.token);
        
        // Brief success animation then redirect
        setTimeout(() => {
          onLogin(response.data.user!, response.data.token!);
        }, 1500);
      } else {
        setError(response.data.error || 'Invalid verification code');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Invalid or expired verification code');
    } finally {
      setIsLoading(false);
    }
  };

  const handleBack = () => {
    setStep('email');
    setOtp('');
    setError(null);
    setTestModeOtp(null);
    setEmailFailed(false);
  };

  const handleOtpChange = (value: string) => {
    // Only allow digits and limit to 6 characters
    const cleaned = value.replace(/\D/g, '').slice(0, 6);
    setOtp(cleaned);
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

        {/* Login Card */}
        <div className="bg-dark-card border border-dark-border rounded-2xl p-8 shadow-2xl">
          {/* Success State */}
          {step === 'success' && (
            <div className="text-center py-8">
              <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-low/20 text-low mb-4">
                <CheckCircle className="w-8 h-8" />
              </div>
              <h2 className="text-xl font-semibold text-white mb-2">Login Successful!</h2>
              <p className="text-slate-400">Redirecting to dashboard...</p>
            </div>
          )}

          {/* Email Step */}
          {step === 'email' && (
            <>
              <div className="text-center mb-6">
                <h2 className="text-xl font-semibold text-white">Welcome Back</h2>
                <p className="text-slate-400 text-sm mt-1">Enter your email to receive a verification code</p>
              </div>

              <form onSubmit={handleRequestOTP} className="space-y-5">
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
                        "transition-all duration-200",
                        error ? "border-critical" : "border-dark-border"
                      )}
                      placeholder="you@example.com"
                      required
                    />
                  </div>
                </div>

                {error && (
                  <div className="bg-critical/10 border border-critical/30 text-critical px-4 py-3 rounded-lg text-sm">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={isLoading || !email}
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
                      <span>Sending Code...</span>
                    </>
                  ) : (
                    <>
                      <span>Continue</span>
                      <ArrowRight className="w-5 h-5" />
                    </>
                  )}
                </button>
              </form>

              {/* Register Link */}
              <div className="mt-6 pt-6 border-t border-dark-border text-center">
                <p className="text-slate-400 text-sm mb-3">Don't have an account?</p>
                <button
                  onClick={onRegisterClick}
                  className={clsx(
                    "w-full flex items-center justify-center gap-2 px-4 py-3 rounded-lg",
                    "bg-dark-bg border border-dark-border",
                    "text-slate-300 font-medium",
                    "hover:border-quantum hover:text-quantum",
                    "transition-all duration-200"
                  )}
                >
                  <UserPlus className="w-5 h-5" />
                  <span>Register Now</span>
                </button>
              </div>
            </>
          )}

          {/* OTP Verification Step */}
          {step === 'otp' && (
            <>
              <div className="text-center mb-6">
                <h2 className="text-xl font-semibold text-white">Enter Verification Code</h2>
                <p className="text-slate-400 text-sm mt-1">
                  We sent a 6-digit code to<br />
                  <span className="text-quantum font-medium">{emailMasked}</span>
                </p>
              </div>

              {/* Test Mode Notice */}
              {testModeOtp && (
                <div className="mb-4 bg-quantum/10 border border-quantum/30 rounded-lg p-4">
                  <p className="text-quantum text-sm text-center">
                    <strong>Test Mode:</strong> Your OTP is <span className="font-mono text-lg">{testModeOtp}</span>
                  </p>
                </div>
              )}

              <form onSubmit={handleVerifyOTP} className="space-y-5">
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Verification Code
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <KeyRound className="h-5 w-5 text-slate-500" />
                    </div>
                    <input
                      type="text"
                      inputMode="numeric"
                      value={otp}
                      onChange={(e) => handleOtpChange(e.target.value)}
                      className={clsx(
                        "w-full pl-10 pr-4 py-3 bg-dark-bg border rounded-lg text-white placeholder-slate-500",
                        "focus:outline-none focus:ring-2 focus:ring-quantum focus:border-transparent",
                        "transition-all duration-200 text-center text-2xl tracking-[0.5em] font-mono",
                        error ? "border-critical" : "border-dark-border"
                      )}
                      placeholder="000000"
                      maxLength={6}
                      required
                    />
                  </div>
                </div>

                {error && (
                  <div className="bg-critical/10 border border-critical/30 text-critical px-4 py-3 rounded-lg text-sm">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={isLoading || otp.length !== 6}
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
                      <span>Verifying...</span>
                    </>
                  ) : (
                    <>
                      <Shield className="w-5 h-5" />
                      <span>Verify & Sign In</span>
                    </>
                  )}
                </button>
              </form>

              {/* Back Button */}
              <button
                onClick={handleBack}
                className="w-full mt-4 flex items-center justify-center gap-2 text-slate-400 hover:text-white transition-colors"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Use a different email</span>
              </button>

              {/* Resend Code */}
              <div className="mt-6 pt-6 border-t border-dark-border text-center">
                <p className="text-slate-500 text-sm">
                  Didn't receive the code?{' '}
                  <button
                    onClick={() => handleRequestOTP()}
                    disabled={isLoading}
                    className="text-quantum hover:underline disabled:opacity-50"
                  >
                    Resend
                  </button>
                </p>
                <p className="text-slate-500 text-xs mt-2">Code expires in 10 minutes</p>
              </div>
            </>
          )}
        </div>

        {/* Footer */}
        <p className="text-center text-slate-500 text-sm mt-6">
          Secure OTP-based authentication for enhanced security
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
