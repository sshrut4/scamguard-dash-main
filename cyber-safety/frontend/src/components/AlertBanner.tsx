import React from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, Info, AlertCircle, X } from 'lucide-react';

interface AlertBannerProps {
  alert: {
    id: string;
    title: string;
    message: string;
    alert_type: string;
    active: boolean;
  };
  onDismiss?: (id: string) => void;
}

const alertStyles = {
  warning: {
    bg: 'bg-yellow-50 border-yellow-200',
    text: 'text-yellow-800',
    icon: AlertTriangle,
    iconColor: 'text-yellow-600'
  },
  info: {
    bg: 'bg-blue-50 border-blue-200',
    text: 'text-blue-800',
    icon: Info,
    iconColor: 'text-blue-600'
  },
  critical: {
    bg: 'bg-red-50 border-red-200',
    text: 'text-red-800',
    icon: AlertCircle,
    iconColor: 'text-red-600'
  }
};

export function AlertBanner({ alert, onDismiss }: AlertBannerProps) {
  const style = alertStyles[alert.alert_type as keyof typeof alertStyles] || alertStyles.info;
  const Icon = style.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className={`border rounded-lg p-4 ${style.bg} ${style.text}`}
    >
      <div className="flex items-start space-x-3">
        <Icon className={`h-5 w-5 ${style.iconColor} mt-0.5 flex-shrink-0`} />
        <div className="flex-1">
          <h4 className="font-semibold">{alert.title}</h4>
          <p className="text-sm mt-1">{alert.message}</p>
        </div>
        {onDismiss && (
          <button
            onClick={() => onDismiss(alert.id)}
            className={`${style.iconColor} hover:opacity-70 transition-opacity`}
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>
    </motion.div>
  );
}
