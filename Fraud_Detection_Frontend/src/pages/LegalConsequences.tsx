import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Scale, 
  Globe, 
  Phone, 
  ExternalLink, 
  Download, 
  AlertTriangle,
  Shield,
  Gavel,
  FileText,
  Info
} from 'lucide-react';

interface LegalSection {
  section: string;
  description: string;
  punishment: string;
  fine?: string;
  imprisonment?: string;
  examples: string[];
}

interface CountryLaws {
  country: string;
  flag: string;
  primaryAct: string;
  sections: LegalSection[];
  reportingPortal: string;
  emergencyNumber: string;
  cybercrimeHelpline: string;
}

const legalData: CountryLaws[] = [
  {
    country: "India",
    flag: "🇮🇳",
    primaryAct: "Information Technology Act, 2000 & Indian Penal Code",
    sections: [
      {
        section: "Section 66D (IT Act)",
        description: "Punishment for cheating by personation by using computer resource",
        punishment: "Imprisonment up to 3 years + Fine up to ₹1 Lakh",
        fine: "₹1,00,000",
        imprisonment: "3 years",
        examples: ["Phishing attacks", "Fake website creation", "Identity theft for financial gain"]
      },
      {
        section: "Section 66C (IT Act)",
        description: "Punishment for identity theft",
        punishment: "Imprisonment up to 3 years + Fine up to ₹1 Lakh",
        fine: "₹1,00,000",
        imprisonment: "3 years",
        examples: ["Using someone's identity documents", "Impersonation on social media", "Unauthorized use of digital signatures"]
      },
      {
        section: "Section 67 (IT Act)",
        description: "Publishing or transmitting obscene material in electronic form",
        punishment: "First conviction: 3 years + ₹5 Lakh fine, Subsequent: 5 years + ₹10 Lakh fine",
        fine: "₹5-10 Lakh",
        imprisonment: "3-5 years",
        examples: ["Deepfake pornography", "Morphed images", "Obscene content sharing"]
      },
      {
        section: "IPC 419/420",
        description: "Cheating by personation and cheating",
        punishment: "Imprisonment up to 7 years + Fine",
        fine: "As per court discretion",
        imprisonment: "7 years",
        examples: ["Online fraud", "Investment scams", "Lottery fraud"]
      },
      {
        section: "Section 66B (IT Act)",
        description: "Punishment for dishonestly receiving stolen computer resource",
        punishment: "Imprisonment up to 3 years + Fine up to ₹1 Lakh",
        fine: "₹1,00,000",
        imprisonment: "3 years",
        examples: ["Receiving stolen data", "Using hacked accounts", "Trading in stolen digital assets"]
      }
    ],
    reportingPortal: "https://cybercrime.gov.in",
    emergencyNumber: "112",
    cybercrimeHelpline: "1930"
  },
  {
    country: "United States",
    flag: "🇺🇸",
    primaryAct: "Computer Fraud and Abuse Act (CFAA) & Wire Fraud Act",
    sections: [
      {
        section: "18 U.S.C. § 1343 (Wire Fraud)",
        description: "Fraud committed using electronic communications",
        punishment: "Up to 20 years imprisonment + Fines up to $250,000",
        fine: "$250,000",
        imprisonment: "20 years",
        examples: ["Email phishing", "Online investment fraud", "Romance scams"]
      },
      {
        section: "18 U.S.C. § 1030 (CFAA)",
        description: "Computer fraud and unauthorized access",
        punishment: "Up to 10 years imprisonment for first offense, 20 years for repeat",
        fine: "$250,000",
        imprisonment: "10-20 years",
        examples: ["Hacking", "Data breaches", "Malware distribution"]
      },
      {
        section: "Identity Theft Act",
        description: "Unlawful use of personal identifying information",
        punishment: "Up to 15 years imprisonment + Fines",
        fine: "Up to $250,000",
        imprisonment: "15 years",
        examples: ["Credit card fraud", "Social security fraud", "Medical identity theft"]
      }
    ],
    reportingPortal: "https://www.ic3.gov",
    emergencyNumber: "911",
    cybercrimeHelpline: "1-877-FTC-HELP"
  },
  {
    country: "United Kingdom",
    flag: "🇬🇧",
    primaryAct: "Computer Misuse Act 1990 & Fraud Act 2006",
    sections: [
      {
        section: "Computer Misuse Act Section 1",
        description: "Unauthorized access to computer material",
        punishment: "Up to 2 years imprisonment + Unlimited fine",
        fine: "Unlimited",
        imprisonment: "2 years",
        examples: ["Hacking attempts", "Unauthorized login", "Password cracking"]
      },
      {
        section: "Fraud Act 2006",
        description: "Fraud by false representation",
        punishment: "Up to 10 years imprisonment + Unlimited fine",
        fine: "Unlimited",
        imprisonment: "10 years",
        examples: ["Online shopping fraud", "Investment scams", "Insurance fraud"]
      },
      {
        section: "Computer Misuse Act Section 3A",
        description: "Making, supplying or obtaining articles for use in computer misuse offences",
        punishment: "Up to 10 years imprisonment + Unlimited fine",
        fine: "Unlimited",
        imprisonment: "10 years",
        examples: ["Malware creation", "Hacking tools distribution", "Botnet operations"]
      }
    ],
    reportingPortal: "https://www.actionfraud.police.uk",
    emergencyNumber: "999",
    cybercrimeHelpline: "0300 123 2040"
  },
  {
    country: "European Union",
    flag: "🇪🇺",
    primaryAct: "GDPR & Network and Information Security Directive",
    sections: [
      {
        section: "GDPR Article 83",
        description: "Administrative fines for data protection violations",
        punishment: "Fines up to €20 million or 4% of annual global turnover",
        fine: "€20M or 4% turnover",
        imprisonment: "Varies by member state",
        examples: ["Data breaches", "Unauthorized data processing", "Privacy violations"]
      },
      {
        section: "Cybercrime Directive 2013/40/EU",
        description: "Attacks against information systems",
        punishment: "Minimum 2 years imprisonment for serious cases",
        fine: "Varies by member state",
        imprisonment: "2+ years",
        examples: ["System interference", "Data interference", "Illegal access"]
      }
    ],
    reportingPortal: "https://www.europol.europa.eu/report-a-crime",
    emergencyNumber: "112",
    cybercrimeHelpline: "Varies by country"
  }
];

const emergencyContacts = [
  {
    country: "India",
    contacts: [
      { name: "National Cybercrime Helpline", number: "1930", available: "24/7" },
      { name: "Women Helpline", number: "181", available: "24/7" },
      { name: "Emergency Services", number: "112", available: "24/7" },
      { name: "Cyber Crime Portal", url: "https://cybercrime.gov.in", type: "website" }
    ]
  },
  {
    country: "USA",
    contacts: [
      { name: "FBI Internet Crime Complaint Center", url: "https://www.ic3.gov", type: "website" },
      { name: "FTC Consumer Sentinel", number: "1-877-FTC-HELP", available: "Business hours" },
      { name: "Emergency Services", number: "911", available: "24/7" }
    ]
  },
  {
    country: "United Kingdom",
    contacts: [
      { name: "Action Fraud", number: "0300 123 2040", available: "24/7" },
      { name: "Emergency Services", number: "999", available: "24/7" },
      { name: "Get Safe Online", url: "https://www.getsafeonline.org", type: "website" }
    ]
  }
];

export default function LegalConsequences() {
  const [selectedCountry, setSelectedCountry] = useState("India");

  const downloadLegalGuide = (country: string) => {
    // Mock download functionality
    const content = `
Legal Guide: Cyber Crime Laws in ${country}

This document contains comprehensive information about cyber crime laws and punishments in ${country}.

Generated by ScamGuard - ${new Date().toLocaleDateString()}
    `;
    
    const blob = new Blob([content], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `cybercrime_laws_${country.toLowerCase()}.txt`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  };

  const currentCountryData = legalData.find(data => data.country === selectedCountry);

  return (
    <div className="space-y-6 fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold gradient-text flex items-center gap-2">
            <Scale className="h-8 w-8" />
            Legal Consequences
          </h2>
          <p className="text-muted-foreground mt-2">
            Understand cyber crime laws and punishments worldwide
          </p>
        </div>
        <Button
          onClick={() => downloadLegalGuide(selectedCountry)}
          className="hover-lift"
        >
          <Download className="h-4 w-4 mr-2" />
          Download Legal Guide
        </Button>
      </div>

      {/* Warning Alert */}
      <Alert className="border-destructive/50 bg-destructive/5">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          <strong>Legal Disclaimer:</strong> This information is for educational purposes only. 
          Laws may vary and change over time. Always consult with legal professionals for specific cases.
        </AlertDescription>
      </Alert>

      <Tabs defaultValue="laws" className="space-y-6">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="laws" className="flex items-center gap-2">
            <Gavel className="h-4 w-4" />
            Cyber Laws
          </TabsTrigger>
          <TabsTrigger value="punishments" className="flex items-center gap-2">
            <Shield className="h-4 w-4" />
            Punishments
          </TabsTrigger>
          <TabsTrigger value="contacts" className="flex items-center gap-2">
            <Phone className="h-4 w-4" />
            Emergency Contacts
          </TabsTrigger>
        </TabsList>

        <TabsContent value="laws" className="space-y-6">
          {/* Country Selection */}
          <Card className="shadow-card">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Globe className="h-5 w-5" />
                Select Country/Region
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {legalData.map((country) => (
                  <Button
                    key={country.country}
                    variant={selectedCountry === country.country ? "default" : "outline"}
                    onClick={() => setSelectedCountry(country.country)}
                    className="h-auto p-4 flex flex-col items-center gap-2 hover-lift"
                  >
                    <span className="text-2xl">{country.flag}</span>
                    <span className="text-sm font-medium">{country.country}</span>
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Legal Sections */}
          {currentCountryData && (
            <Card className="shadow-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  {currentCountryData.flag}
                  {currentCountryData.country} - {currentCountryData.primaryAct}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                {currentCountryData.sections.map((section, index) => (
                  <div key={index} className="border rounded-lg p-4 space-y-3 hover-lift">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-semibold text-lg">{section.section}</h4>
                        <p className="text-muted-foreground mt-1">{section.description}</p>
                      </div>
                      <Badge variant="destructive" className="ml-2">
                        Criminal Offense
                      </Badge>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <div className="flex items-center gap-2">
                          <Gavel className="h-4 w-4 text-destructive" />
                          <span className="font-medium">Imprisonment:</span>
                          <span>{section.imprisonment}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <FileText className="h-4 w-4 text-warning" />
                          <span className="font-medium">Fine:</span>
                          <span>{section.fine}</span>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <span className="font-medium text-sm">Common Examples:</span>
                        <ul className="text-sm text-muted-foreground space-y-1">
                          {section.examples.map((example, idx) => (
                            <li key={idx} className="flex items-center gap-2">
                              <div className="h-1 w-1 bg-muted-foreground rounded-full" />
                              {example}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="punishments" className="space-y-6">
          <div className="grid gap-6">
            {legalData.map((country) => (
              <Card key={country.country} className="shadow-card hover-lift">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <span className="text-2xl">{country.flag}</span>
                    {country.country}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {country.sections.map((section, index) => (
                      <div key={index} className="border rounded-lg p-3 space-y-2">
                        <h5 className="font-medium text-sm">{section.section}</h5>
                        <div className="space-y-1 text-xs">
                          <div className="flex justify-between">
                            <span>Max Prison:</span>
                            <Badge variant="destructive" className="text-xs">
                              {section.imprisonment}
                            </Badge>
                          </div>
                          <div className="flex justify-between">
                            <span>Max Fine:</span>
                            <Badge variant="secondary" className="text-xs">
                              {section.fine}
                            </Badge>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="contacts" className="space-y-6">
          <div className="grid gap-6">
            {emergencyContacts.map((countryContacts) => (
              <Card key={countryContacts.country} className="shadow-card">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Phone className="h-5 w-5" />
                    {countryContacts.country} - Emergency Contacts
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {countryContacts.contacts.map((contact, index) => (
                      <div key={index} className="border rounded-lg p-4 space-y-2 hover-lift">
                        <h5 className="font-medium">{contact.name}</h5>
                        {contact.number && (
                          <div className="flex items-center gap-2">
                            <Phone className="h-4 w-4 text-primary" />
                            <a 
                              href={`tel:${contact.number}`}
                              className="text-primary hover:underline"
                            >
                              {contact.number}
                            </a>
                          </div>
                        )}
                        {contact.url && (
                          <div className="flex items-center gap-2">
                            <ExternalLink className="h-4 w-4 text-primary" />
                            <a 
                              href={contact.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-primary hover:underline"
                            >
                              Visit Website
                            </a>
                          </div>
                        )}
                        {contact.available && (
                          <div className="flex items-center gap-2">
                            <Info className="h-4 w-4 text-muted-foreground" />
                            <span className="text-sm text-muted-foreground">
                              Available: {contact.available}
                            </span>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
