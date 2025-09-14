import React from 'react';
import { motion } from 'framer-motion';
import { 
  ShieldCheck, 
  Link, 
  Lock, 
  PhoneOff, 
  VideoOff, 
  AlertTriangle,
  Info,
  CheckCircle
} from 'lucide-react';

interface TipCardProps {
  tip: {
    id: string;
    category: string;
    title: string;
    description: string;
    icon: string;
    priority: string;
  };
  index: number;
}

const iconMap = {
  'shield-check': ShieldCheck,
  'link': Link,
  'lock': Lock,
  'phone-off': PhoneOff,
  'video-off': VideoOff,
  'alert-triangle': AlertTriangle,
  'info': Info,
  'check-circle': CheckCircle,
};

const priorityColors = {
  high: 'border-red-200 bg-red-50 text-red-800',
  medium: 'border-yellow-200 bg-yellow-50 text-yellow-800',
  low: 'border-green-200 bg-green-50 text-green-800',
};

export function TipCard({ tip, index }: TipCardProps) {
  const Icon = iconMap[tip.icon as keyof typeof iconMap] || Info;
  const priorityClass = priorityColors[tip.priority as keyof typeof priorityColors] || priorityColors.medium;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.1 }}
      className="bg-white rounded-lg shadow-md hover:shadow-lg transition-all duration-300 card-hover border border-gray-200"
    >
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Icon className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">{tip.title}</h3>
              <p className="text-sm text-gray-500">{tip.category}</p>
            </div>
          </div>
          <span className={`px-2 py-1 text-xs font-medium rounded-full border ${priorityClass}`}>
            {tip.priority}
          </span>
        </div>
        
        <p className="text-gray-700 leading-relaxed">{tip.description}</p>
        
        <div className="mt-4 pt-4 border-t border-gray-100">
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-400">Tip ID: {tip.id}</span>
            <CheckCircle className="h-4 w-4 text-green-500" />
          </div>
        </div>
      </div>
    </motion.div>
  );
}
