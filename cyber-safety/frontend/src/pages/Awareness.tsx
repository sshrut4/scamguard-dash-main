import React from 'react';
import { motion } from 'framer-motion';
import { 
  AlertTriangle, 
  CheckCircle, 
  X, 
  Phone, 
  Mail, 
  CreditCard,
  MessageSquare,
  Video,
  Shield
} from 'lucide-react';

export function Awareness() {
  const fraudTypes = [
    {
      title: 'Phishing Emails',
      description: 'Fraudulent emails designed to steal personal information',
      icon: Mail,
      color: 'bg-red-500',
      dos: [
        'Verify sender through official channels',
        'Check for spelling and grammar errors',
        'Hover over links to see actual URLs',
        'Use official websites directly'
      ],
      donts: [
        'Click suspicious links',
        'Download unexpected attachments',
        'Share personal information via email',
        'Trust urgent payment requests'
      ]
    },
    {
      title: 'Phone Scams',
      description: 'Fraudulent calls requesting sensitive information',
      icon: Phone,
      color: 'bg-orange-500',
      dos: [
        'Hang up and call official numbers',
        'Ask for caller ID and verification',
        'Take time to verify claims',
        'Report suspicious calls'
      ],
      donts: [
        'Share OTPs or passwords',
        'Give banking details over phone',
        'Make immediate payments',
        'Trust caller ID displays'
      ]
    },
    {
      title: 'Credit Card Fraud',
      description: 'Unauthorized use of credit card information',
      icon: CreditCard,
      color: 'bg-purple-500',
      dos: [
        'Monitor statements regularly',
        'Use secure payment methods',
        'Enable transaction alerts',
        'Report suspicious activity immediately'
      ],
      donts: [
        'Share card details on unsecured sites',
        'Save card info on public computers',
        'Ignore small unauthorized charges',
        'Use cards on suspicious websites'
      ]
    },
    {
      title: 'Social Media Scams',
      description: 'Fraudulent schemes through social platforms',
      icon: MessageSquare,
      color: 'bg-blue-500',
      dos: [
        'Verify friend requests carefully',
        'Use strong privacy settings',
        'Be cautious with personal info',
        'Report suspicious accounts'
      ],
      donts: [
        'Accept unknown friend requests',
        'Click suspicious links in messages',
        'Share location publicly',
        'Trust "get rich quick" schemes'
      ]
    },
    {
      title: 'Deepfake Videos',
      description: 'AI-generated fake videos for fraud',
      icon: Video,
      color: 'bg-green-500',
      dos: [
        'Verify through multiple channels',
        'Look for visual inconsistencies',
        'Use voice verification',
        'Be skeptical of urgent requests'
      ],
      donts: [
        'Trust video calls alone',
        'Make immediate decisions',
        'Share sensitive information',
        'Ignore your instincts'
      ]
    }
  ];

  const generalTips = [
    {
      category: 'Password Security',
      tips: [
        'Use unique passwords for each account',
        'Enable two-factor authentication',
        'Use a reputable password manager',
        'Avoid personal information in passwords'
      ]
    },
    {
      category: 'Online Shopping',
      tips: [
        'Shop only on secure websites (HTTPS)',
        'Use credit cards instead of debit cards',
        'Check seller reviews and ratings',
        'Avoid deals that seem too good to be true'
      ]
    },
    {
      category: 'Wi-Fi Security',
      tips: [
        'Avoid public Wi-Fi for sensitive activities',
        'Use VPN on public networks',
        'Keep your home Wi-Fi password protected',
        'Regularly update router firmware'
      ]
    }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <section className="bg-gradient-to-r from-orange-500 to-red-600 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <div className="flex justify-center mb-6">
              <div className="p-4 bg-white/20 rounded-full">
                <AlertTriangle className="h-12 w-12" />
              </div>
            </div>
            <h1 className="text-4xl font-bold mb-4">
              Cyber Awareness Training
            </h1>
            <p className="text-xl opacity-90 max-w-3xl mx-auto">
              Learn to identify and protect yourself from common cyber threats. 
              Knowledge is your best defense against online fraud.
            </p>
          </motion.div>
        </div>
      </section>

      {/* Fraud Types */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Common Fraud Types & Prevention
          </h2>
          <p className="text-lg text-gray-600">
            Learn about different types of cyber threats and how to protect yourself.
          </p>
        </motion.div>

        <div className="space-y-8">
          {fraudTypes.map((fraud, index) => {
            const Icon = fraud.icon;
            return (
              <motion.div
                key={fraud.title}
                initial={{ opacity: 0, x: index % 2 === 0 ? -20 : 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.6, delay: 0.3 + index * 0.1 }}
                className="bg-white rounded-xl shadow-lg overflow-hidden"
              >
                <div className="p-8">
                  <div className="flex items-center mb-6">
                    <div className={`p-3 ${fraud.color} rounded-lg mr-4`}>
                      <Icon className="h-8 w-8 text-white" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-bold text-gray-900">{fraud.title}</h3>
                      <p className="text-gray-600">{fraud.description}</p>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-8">
                    {/* Do's */}
                    <div className="space-y-4">
                      <h4 className="text-lg font-semibold text-green-700 flex items-center">
                        <CheckCircle className="h-5 w-5 mr-2" />
                        What to DO
                      </h4>
                      <ul className="space-y-2">
                        {fraud.dos.map((item, i) => (
                          <li key={i} className="flex items-start">
                            <CheckCircle className="h-4 w-4 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{item}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Don'ts */}
                    <div className="space-y-4">
                      <h4 className="text-lg font-semibold text-red-700 flex items-center">
                        <X className="h-5 w-5 mr-2" />
                        What NOT to DO
                      </h4>
                      <ul className="space-y-2">
                        {fraud.donts.map((item, i) => (
                          <li key={i} className="flex items-start">
                            <X className="h-4 w-4 text-red-500 mr-2 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{item}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* General Security Tips */}
      <section className="bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.8 }}
            className="text-center mb-12"
          >
            <div className="flex justify-center mb-4">
              <div className="p-3 bg-blue-100 rounded-full">
                <Shield className="h-8 w-8 text-blue-600" />
              </div>
            </div>
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Essential Security Practices
            </h2>
            <p className="text-lg text-gray-600">
              Follow these fundamental security practices to stay protected online.
            </p>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-8">
            {generalTips.map((category, index) => (
              <motion.div
                key={category.category}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 1 + index * 0.1 }}
                className="bg-gray-50 rounded-lg p-6"
              >
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  {category.category}
                </h3>
                <ul className="space-y-3">
                  {category.tips.map((tip, i) => (
                    <li key={i} className="flex items-start">
                      <CheckCircle className="h-4 w-4 text-blue-500 mr-2 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700 text-sm">{tip}</span>
                    </li>
                  ))}
                </ul>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Call to Action */}
      <section className="bg-gradient-to-r from-blue-600 to-purple-600 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 1.4 }}
            className="text-center"
          >
            <h2 className="text-3xl font-bold mb-4">
              Test Your Knowledge
            </h2>
            <p className="text-xl mb-8 opacity-90">
              Ready to put your cybersecurity knowledge to the test?
            </p>
            <a
              href="/quiz"
              className="inline-flex items-center px-8 py-4 bg-white text-blue-600 font-semibold rounded-lg hover:bg-gray-100 transition-colors shadow-lg"
            >
              Take the Quiz
              <AlertTriangle className="ml-2 h-5 w-5" />
            </a>
          </motion.div>
        </div>
      </section>
    </div>
  );
}
