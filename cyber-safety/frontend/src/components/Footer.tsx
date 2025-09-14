import React from 'react';
import { Shield, Mail, Phone, ExternalLink } from 'lucide-react';

export function Footer() {
  const currentYear = new Date().getFullYear();

  const emergencyContacts = [
    { name: 'Cyber Crime Helpline (India)', number: '1930', link: 'tel:1930' },
    { name: 'National Cyber Security Hotline', number: '155260', link: 'tel:155260' },
  ];

  const resources = [
    { name: 'Cyber Crime Portal', url: 'https://cybercrime.gov.in', external: true },
    { name: 'CERT-In', url: 'https://cert-in.org.in', external: true },
    { name: 'FBI IC3', url: 'https://ic3.gov', external: true },
  ];

  return (
    <footer className="bg-gray-900 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Brand Section */}
          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <Shield className="h-8 w-8 text-blue-400" />
              <span className="text-xl font-bold">CyberSafe</span>
            </div>
            <p className="text-gray-300 text-sm">
              Empowering users with knowledge and tools to stay safe in the digital world.
              Education is the best defense against cyber threats.
            </p>
          </div>

          {/* Emergency Contacts */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-white">Emergency Contacts</h3>
            <div className="space-y-2">
              {emergencyContacts.map((contact, index) => (
                <div key={index} className="flex items-center space-x-2 text-sm">
                  <Phone className="h-4 w-4 text-red-400" />
                  <span className="text-gray-300">{contact.name}:</span>
                  <a 
                    href={contact.link}
                    className="text-blue-400 hover:text-blue-300 font-medium"
                  >
                    {contact.number}
                  </a>
                </div>
              ))}
            </div>
          </div>

          {/* Resources */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-white">Useful Resources</h3>
            <div className="space-y-2">
              {resources.map((resource, index) => (
                <a
                  key={index}
                  href={resource.url}
                  target={resource.external ? "_blank" : "_self"}
                  rel={resource.external ? "noopener noreferrer" : ""}
                  className="flex items-center space-x-2 text-sm text-gray-300 hover:text-blue-400 transition-colors"
                >
                  <ExternalLink className="h-4 w-4" />
                  <span>{resource.name}</span>
                </a>
              ))}
            </div>
          </div>
        </div>

        {/* Bottom Section */}
        <div className="mt-8 pt-8 border-t border-gray-700">
          <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            <p className="text-sm text-gray-400">
              © {currentYear} CyberSafe. Built to protect and educate.
            </p>
            <div className="flex items-center space-x-4 text-sm text-gray-400">
              <span>Stay Safe Online</span>
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}
