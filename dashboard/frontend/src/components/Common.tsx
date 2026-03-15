import React from 'react';
import clsx from 'clsx';

export const Card: React.FC<{
  children: React.ReactNode;
  className?: string;
  title?: string;
}> = ({ children, className, title }) => (
  <div className={clsx('card-base', className)}>
    {title && <h3 className="text-lg font-semibold mb-4">{title}</h3>}
    {children}
  </div>
);

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  change?: number;
  icon?: React.ReactNode;
}> = ({ label, value, change, icon }) => (
  <Card className="bg-gradient-to-br from-dark-card to-slate-900">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-slate-400 text-sm font-medium">{label}</p>
        <p className="text-3xl font-bold mt-2">{value}</p>
        {change !== undefined && (
          <p className={clsx('text-sm mt-2', change > 0 ? 'text-low' : 'text-critical')}>
            {change > 0 ? '+' : ''}{change}% vs last hour
          </p>
        )}
      </div>
      {icon && <div className="text-quantum text-3xl opacity-50">{icon}</div>}
    </div>
  </Card>
);

export const Alert: React.FC<{
  type: 'critical' | 'high' | 'medium' | 'low' | 'info';
  title: string;
  message: string;
  onClose?: () => void;
}> = ({ type, title, message, onClose }) => {
  const colorClasses = {
    critical: 'bg-critical/20 border-critical/50 text-critical',
    high: 'bg-high/20 border-high/50 text-high',
    medium: 'bg-medium/20 border-medium/50 text-medium',
    low: 'bg-low/20 border-low/50 text-low',
    info: 'bg-blue-600/20 border-blue-600/50 text-blue-400',
  };

  return (
    <div className={clsx('card-base border', colorClasses[type])}>
      <div className="flex justify-between items-start">
        <div>
          <h4 className="font-semibold">{title}</h4>
          <p className="text-sm opacity-90 mt-1">{message}</p>
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="text-xl opacity-75 hover:opacity-100"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
};

export const Button: React.FC<{
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  disabled?: boolean;
  onClick?: () => void;
  className?: string;
}> = ({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  onClick,
  className,
}) => {
  const baseClasses = 'font-medium rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed';
  const variantClasses = {
    primary: 'bg-blue-600 text-white hover:bg-blue-700',
    secondary: 'bg-dark-border text-white hover:bg-slate-600',
    danger: 'bg-critical text-white hover:bg-red-600',
  };
  const sizeClasses = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-4 py-2',
    lg: 'px-6 py-3 text-lg',
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled || loading}
      className={clsx(
        baseClasses,
        variantClasses[variant],
        sizeClasses[size],
        className
      )}
    >
      {loading ? '⏳ Loading...' : children}
    </button>
  );
};

export const Badge: React.FC<{
  children: React.ReactNode;
  severity?: 'critical' | 'high' | 'medium' | 'low';
  className?: string;
}> = ({ children, severity, className }) => {
  const severityClasses = {
    critical: 'severity-critical',
    high: 'severity-high',
    medium: 'severity-medium',
    low: 'severity-low',
  };

  return (
    <span
      className={clsx(
        'badge',
        severity ? severityClasses[severity] : 'bg-slate-700 text-white',
        className
      )}
    >
      {children}
    </span>
  );
};

export const LoadingSpinner: React.FC = () => (
  <div className="flex items-center justify-center">
    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-quantum"></div>
  </div>
);

export const ErrorMessage: React.FC<{ message: string }> = ({ message }) => (
  <Alert type="critical" title="Error" message={message} />
);
