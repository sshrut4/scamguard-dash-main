import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  Shield, 
  BookOpen, 
  AlertTriangle, 
  Scale, 
  Brain,
  ArrowRight,
  Users,
  TrendingUp,
  Award
} from 'lucide-react';
import { AlertBanner } from '../components/AlertBanner';
import axios from 'axios';

interface Alert {
  id: string;
  title: string;
  message: string;
  alert_type: string;
  active: boolean;
}

interface Stats {
  total_tips: number;
  total_laws: number;
  total_quiz_questions: number;
  active_alerts: number;
}

export function Home() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [alertsResponse, statsResponse] = await Promise.all([
          axios.get('http://localhost:8001/api/alerts'),
          axios.get('http://localhost:8001/api/stats')
        ]);
        
        setAlerts(alertsResponse.data.alerts || []);
        setStats(statsResponse.data);
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const features = [
    {
      title: 'Learn Safety Tips',
      description: 'Discover essential cybersecurity tips to protect yourself from online threats.',
      icon: BookOpen,
      href: '/tips',
      color: 'bg-blue-500',
      stats: stats?.total_tips || 0,
      statsLabel: 'Safety Tips'
    },
    {
      title: 'Awareness Training',
      description: 'Interactive modules to understand common fraud types and prevention methods.',
      icon: AlertTriangle,
      href: '/awareness',
      color: 'bg-orange-500',
      stats: '5+',
      statsLabel: 'Training Modules'
    },
    {
      title: 'Know Cyber Laws',
      description: 'Learn about cybercrime laws and punishments across different countries.',
      icon: Scale,
      href: '/laws',
      color: 'bg-purple-500',
      stats: stats?.total_laws || 0,
      statsLabel: 'Legal References'
    },
    {
      title: 'Test Your Knowledge',
      description: 'Take our gamified quiz to test and improve your cybersecurity awareness.',
      icon: Brain,
      href: '/quiz',
      color: 'bg-green-500',
      stats: stats?.total_quiz_questions || 0,
      statsLabel: 'Quiz Questions'
    }
  ];

  const dismissAlert = (alertId: string) => {
    setAlerts(alerts.filter(alert => alert.id !== alertId));
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="text-center"
          >
            <div className="flex justify-center mb-6">
              <div className="p-4 bg-blue-100 rounded-full pulse-glow">
                <Shield className="h-16 w-16 text-blue-600" />
              </div>
            </div>
            
            <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
              Stay Safe in the
              <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                {' '}Digital World
              </span>
            </h1>
            
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Empower yourself with knowledge and tools to protect against cyber threats. 
              Learn, practice, and stay ahead of scammers with our comprehensive cybersecurity education platform.
            </p>

            {/* Stats */}
            {stats && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8, delay: 0.2 }}
                className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto mb-8"
              >
                <div className="bg-white rounded-lg p-4 shadow-sm">
                  <div className="text-2xl font-bold text-blue-600">{stats.total_tips}</div>
                  <div className="text-sm text-gray-500">Safety Tips</div>
                </div>
                <div className="bg-white rounded-lg p-4 shadow-sm">
                  <div className="text-2xl font-bold text-purple-600">{stats.total_laws}</div>
                  <div className="text-sm text-gray-500">Legal References</div>
                </div>
                <div className="bg-white rounded-lg p-4 shadow-sm">
                  <div className="text-2xl font-bold text-green-600">{stats.total_quiz_questions}</div>
                  <div className="text-sm text-gray-500">Quiz Questions</div>
                </div>
                <div className="bg-white rounded-lg p-4 shadow-sm">
                  <div className="text-2xl font-bold text-orange-600">{stats.active_alerts}</div>
                  <div className="text-sm text-gray-500">Active Alerts</div>
                </div>
              </motion.div>
            )}

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.4 }}
            >
              <Link
                to="/tips"
                className="inline-flex items-center px-8 py-4 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 transition-colors shadow-lg hover:shadow-xl"
              >
                Get Started
                <ArrowRight className="ml-2 h-5 w-5" />
              </Link>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Alerts Section */}
      {alerts.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-12">
          <div className="space-y-4">
            {alerts.map((alert) => (
              <AlertBanner
                key={alert.id}
                alert={alert}
                onDismiss={dismissAlert}
              />
            ))}
          </div>
        </section>
      )}

      {/* Features Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Comprehensive Cyber Safety Education
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Our platform offers multiple ways to learn and stay protected against cyber threats.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.8 + index * 0.1 }}
              >
                <Link
                  to={feature.href}
                  className="block bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 card-hover group"
                >
                  <div className="p-6">
                    <div className={`w-12 h-12 ${feature.color} rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                    
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {feature.title}
                    </h3>
                    
                    <p className="text-gray-600 mb-4">
                      {feature.description}
                    </p>
                    
                    <div className="flex items-center justify-between">
                      <div className="text-sm text-gray-500">
                        <span className="font-semibold text-gray-900">{feature.stats}</span>
                        <br />
                        {feature.statsLabel}
                      </div>
                      <ArrowRight className="h-5 w-5 text-gray-400 group-hover:text-blue-600 group-hover:translate-x-1 transition-all" />
                    </div>
                  </div>
                </Link>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* Call to Action */}
      <section className="bg-gradient-to-r from-blue-600 to-purple-600 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 1.2 }}
            className="text-center"
          >
            <h2 className="text-3xl font-bold mb-4">
              Ready to Become Cyber Smart?
            </h2>
            <p className="text-xl mb-8 opacity-90">
              Join thousands of users who have improved their cybersecurity awareness.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                to="/quiz"
                className="inline-flex items-center px-6 py-3 bg-white text-blue-600 font-semibold rounded-lg hover:bg-gray-100 transition-colors"
              >
                <Brain className="mr-2 h-5 w-5" />
                Take Quiz
              </Link>
              <Link
                to="/tips"
                className="inline-flex items-center px-6 py-3 border-2 border-white text-white font-semibold rounded-lg hover:bg-white hover:text-blue-600 transition-colors"
              >
                <BookOpen className="mr-2 h-5 w-5" />
                Learn Tips
              </Link>
            </div>
          </motion.div>
        </div>
      </section>
    </div>
  );
}
