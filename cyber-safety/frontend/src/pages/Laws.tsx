import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Scale, Download, ExternalLink, Filter, Loader2, Globe } from 'lucide-react';
import axios from 'axios';

interface CyberLaw {
  id: string;
  country: string;
  law_name: string;
  section: string;
  description: string;
  punishment: string;
  fine_amount?: string;
  imprisonment?: string;
}

export function Laws() {
  const [laws, setLaws] = useState<CyberLaw[]>([]);
  const [filteredLaws, setFilteredLaws] = useState<CyberLaw[]>([]);
  const [countries, setCountries] = useState<string[]>([]);
  const [selectedCountry, setSelectedCountry] = useState<string>('All');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [lawsResponse, countriesResponse] = await Promise.all([
          axios.get('http://localhost:8001/api/laws'),
          axios.get('http://localhost:8001/api/laws/countries')
        ]);
        
        setLaws(lawsResponse.data.laws || []);
        setCountries(['All', ...(countriesResponse.data.countries || [])]);
      } catch (error) {
        console.error('Error fetching laws:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  useEffect(() => {
    let filtered = laws;
    if (selectedCountry !== 'All') {
      filtered = filtered.filter(law => law.country === selectedCountry);
    }
    setFilteredLaws(filtered);
  }, [laws, selectedCountry]);

  const downloadLegalGuide = () => {
    // This would typically generate and download a PDF
    alert('Legal guide download feature would be implemented here');
  };

  const countryFlags = {
    'India': '🇮🇳',
    'USA': '🇺🇸',
    'UK': '🇬🇧',
    'Canada': '🇨🇦',
    'Australia': '🇦🇺',
    'Germany': '🇩🇪',
    'France': '🇫🇷',
    'Japan': '🇯🇵'
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin text-purple-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading cyber laws...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <section className="bg-gradient-to-r from-purple-600 to-indigo-600 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <div className="flex justify-center mb-6">
              <div className="p-4 bg-white/20 rounded-full">
                <Scale className="h-12 w-12" />
              </div>
            </div>
            <h1 className="text-4xl font-bold mb-4">
              Cyber Crime Laws & Punishments
            </h1>
            <p className="text-xl opacity-90 max-w-3xl mx-auto mb-8">
              Understanding legal consequences of cybercrime across different countries. 
              Knowledge of laws helps in both prevention and reporting.
            </p>
            <button
              onClick={downloadLegalGuide}
              className="inline-flex items-center px-6 py-3 bg-white text-purple-600 font-semibold rounded-lg hover:bg-gray-100 transition-colors shadow-lg"
            >
              <Download className="mr-2 h-5 w-5" />
              Download Legal Guide
            </button>
          </motion.div>
        </div>
      </section>

      {/* Filter Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="flex flex-col sm:flex-row gap-4 items-center">
            <div className="flex items-center space-x-2">
              <Filter className="h-5 w-5 text-gray-400" />
              <span className="text-sm font-medium text-gray-700">Filter by Country:</span>
            </div>
            <select
              value={selectedCountry}
              onChange={(e) => setSelectedCountry(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            >
              {countries.map((country) => (
                <option key={country} value={country}>
                  {country === 'All' ? 'All Countries' : `${countryFlags[country as keyof typeof countryFlags] || '🌍'} ${country}`}
                </option>
              ))}
            </select>
            <div className="text-sm text-gray-600 ml-auto">
              Showing {filteredLaws.length} of {laws.length} laws
            </div>
          </div>
        </div>
      </section>

      {/* Laws Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
        {filteredLaws.length > 0 ? (
          <div className="grid gap-6">
            {filteredLaws.map((law, index) => (
              <motion.div
                key={law.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className="bg-white rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden"
              >
                <div className="p-8">
                  <div className="flex items-start justify-between mb-6">
                    <div className="flex items-center space-x-4">
                      <div className="text-4xl">
                        {countryFlags[law.country as keyof typeof countryFlags] || '🌍'}
                      </div>
                      <div>
                        <h3 className="text-2xl font-bold text-gray-900">{law.law_name}</h3>
                        <p className="text-lg text-purple-600 font-semibold">{law.section}</p>
                        <p className="text-sm text-gray-500">{law.country}</p>
                      </div>
                    </div>
                    <div className="p-2 bg-purple-100 rounded-lg">
                      <Scale className="h-6 w-6 text-purple-600" />
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-8">
                    <div>
                      <h4 className="text-lg font-semibold text-gray-900 mb-3">Description</h4>
                      <p className="text-gray-700 leading-relaxed">{law.description}</p>
                    </div>
                    
                    <div>
                      <h4 className="text-lg font-semibold text-gray-900 mb-3">Punishment</h4>
                      <p className="text-gray-700 mb-4">{law.punishment}</p>
                      
                      {(law.fine_amount || law.imprisonment) && (
                        <div className="grid grid-cols-2 gap-4">
                          {law.fine_amount && (
                            <div className="bg-red-50 rounded-lg p-3">
                              <div className="text-sm font-medium text-red-800">Maximum Fine</div>
                              <div className="text-lg font-bold text-red-900">{law.fine_amount}</div>
                            </div>
                          )}
                          {law.imprisonment && (
                            <div className="bg-orange-50 rounded-lg p-3">
                              <div className="text-sm font-medium text-orange-800">Maximum Prison</div>
                              <div className="text-lg font-bold text-orange-900">{law.imprisonment}</div>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="mt-6 pt-6 border-t border-gray-100">
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-gray-400">Law ID: {law.id}</span>
                      <button className="flex items-center space-x-1 text-sm text-purple-600 hover:text-purple-700">
                        <ExternalLink className="h-4 w-4" />
                        <span>View Official Source</span>
                      </button>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center py-12"
          >
            <div className="bg-white rounded-lg shadow-sm p-8">
              <Globe className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No laws found</h3>
              <p className="text-gray-600">
                {selectedCountry !== 'All'
                  ? `No cyber laws available for ${selectedCountry}.`
                  : 'No cyber laws are available at the moment.'}
              </p>
              {selectedCountry !== 'All' && (
                <button
                  onClick={() => setSelectedCountry('All')}
                  className="mt-4 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
                >
                  Show All Countries
                </button>
              )}
            </div>
          </motion.div>
        )}
      </section>

      {/* Emergency Contacts */}
      <section className="bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.8 }}
            className="text-center mb-12"
          >
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Report Cybercrime
            </h2>
            <p className="text-lg text-gray-600">
              If you're a victim of cybercrime, report it to the appropriate authorities.
            </p>
          </motion.div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="text-4xl mb-4">🇮🇳</div>
              <h3 className="text-xl font-semibold mb-2">India</h3>
              <p className="text-gray-600 mb-4">National Cyber Crime Reporting Portal</p>
              <a
                href="https://cybercrime.gov.in"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              >
                <ExternalLink className="mr-2 h-4 w-4" />
                Report Online
              </a>
            </div>

            <div className="text-center">
              <div className="text-4xl mb-4">🇺🇸</div>
              <h3 className="text-xl font-semibold mb-2">USA</h3>
              <p className="text-gray-600 mb-4">FBI Internet Crime Complaint Center</p>
              <a
                href="https://ic3.gov"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              >
                <ExternalLink className="mr-2 h-4 w-4" />
                Report Online
              </a>
            </div>

            <div className="text-center">
              <div className="text-4xl mb-4">🇬🇧</div>
              <h3 className="text-xl font-semibold mb-2">UK</h3>
              <p className="text-gray-600 mb-4">Action Fraud</p>
              <a
                href="https://actionfraud.police.uk"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              >
                <ExternalLink className="mr-2 h-4 w-4" />
                Report Online
              </a>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
