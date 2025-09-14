import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { FileText, Download, AlertTriangle, Shield, User, Calendar, Clock, MapPin } from 'lucide-react';

interface ScamData {
  id: string;
  type: string;
  sender: string;
  message: string;
  timestamp: string;
  riskScore: string;
  keywords: string[];
  suspicious_elements: string[];
}

interface ReportGeneratorProps {
  scamData?: ScamData;
  onReportGenerated?: (reportData: FraudReportData) => void;
}

interface FraudReportData {
  caseId: string;
  reporterInfo: {
    name?: string;
    email?: string;
    phone?: string;
    anonymous: boolean;
  };
  incidentDetails: {
    type: string;
    date: string;
    time: string;
    location?: string;
    description: string;
    evidenceLinks: string[];
  };
  aiAnalysis: {
    riskScore: number;
    flaggedKeywords: string[];
    suspiciousElements: string[];
    confidence: number;
  };
  recommendations: string[];
}

export const ReportGenerator: React.FC<ReportGeneratorProps> = ({ 
  scamData, 
  onReportGenerated 
}) => {
  const [isGenerating, setIsGenerating] = useState(false);
  const [reportData, setReportData] = useState<FraudReportData>({
    caseId: `SCG-${Date.now()}`,
    reporterInfo: {
      anonymous: true
    },
    incidentDetails: {
      type: scamData?.type || 'Email',
      date: new Date().toISOString().split('T')[0],
      time: new Date().toTimeString().split(' ')[0],
      description: scamData?.message || '',
      evidenceLinks: []
    },
    aiAnalysis: {
      riskScore: scamData?.riskScore === 'High' ? 85 : scamData?.riskScore === 'Medium' ? 65 : 35,
      flaggedKeywords: scamData?.keywords || [],
      suspiciousElements: scamData?.suspicious_elements || [],
      confidence: 92
    },
    recommendations: []
  });

  const updateReportData = (section: keyof FraudReportData, data: any) => {
    setReportData(prev => ({
      ...prev,
      [section]: { ...(prev[section] as any), ...data }
    }));
  };

  const handleInputChange = (field: string, value: any, nested?: string) => {
    if (nested) {
      updateReportData(nested as keyof FraudReportData, { [field]: value });
    } else {
      updateReportData(field as keyof FraudReportData, value);
    }
  };

  const generateRecommendations = (riskScore: number, type: string): string[] => {
    const baseRecommendations = [
      "Report to local cybercrime authorities immediately",
      "Block the fraudster's contact information",
      "Do not engage further with the fraudster",
      "Preserve all evidence including screenshots and messages"
    ];

    const typeSpecificRecommendations: Record<string, string[]> = {
      'SMS': ["Report the number to your telecom provider", "Enable SMS spam filtering"],
      'Email': ["Mark as spam and report to email provider", "Check for similar emails in spam folder"],
      'Call': ["Report to Do Not Call Registry", "Use call blocking features"],
      'Video': ["Report deepfake content to platform", "Verify caller identity through alternate means"],
      'Website': ["Report malicious website to browser security", "Clear browser cache and cookies"],
      'Social Media': ["Report the profile/post to platform", "Review and update privacy settings"]
    };

    const riskBasedRecommendations = riskScore > 70 
      ? ["File an FIR at nearest police station", "Contact bank if financial details were shared"]
      : ["Monitor accounts for suspicious activity", "Update passwords for affected accounts"];

    return [
      ...baseRecommendations,
      ...(typeSpecificRecommendations[type] || []),
      ...riskBasedRecommendations
    ];
  };

  const handleGenerateReport = async (format: 'pdf' | 'docx') => {
    setIsGenerating(true);
    
    try {
      const completeReportData: FraudReportData = {
        caseId: reportData.caseId || `SCG-${Date.now()}`,
        reporterInfo: reportData.reporterInfo || { anonymous: true },
        incidentDetails: reportData.incidentDetails || {
          type: 'Other',
          date: new Date().toISOString().split('T')[0],
          time: new Date().toTimeString().split(' ')[0],
          description: '',
          evidenceLinks: []
        },
        aiAnalysis: reportData.aiAnalysis || {
          riskScore: 50,
          flaggedKeywords: [],
          suspiciousElements: [],
          confidence: 80
        },
        recommendations: generateRecommendations(
          reportData.aiAnalysis?.riskScore || 50,
          reportData.incidentDetails?.type || 'Other'
        )
      };

      // Call real backend API for report generation
      const response = await fetch('http://localhost:8000/report/submit', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: completeReportData.reporterInfo?.name || null,
          email: completeReportData.reporterInfo?.email || null,
          scam_type: completeReportData.incidentDetails?.type || 'Other',
          description: completeReportData.incidentDetails?.description || '',
          evidence_path: completeReportData.incidentDetails?.evidenceLinks?.[0] || null,
          date: completeReportData.incidentDetails?.date || null,
          location: completeReportData.incidentDetails?.location || null,
          amount_lost: null,
          fraudster_contact: null
        })
      });

      if (response.ok) {
        const result = await response.json();
        
        // Download PDF report
        if (format === 'pdf') {
          window.open(`http://localhost:8000${result.pdf_report}`, '_blank');
        } else {
          window.open(`http://localhost:8000${result.docx_report}`, '_blank');
        }

        // Add success notification
        if ((window as any).addNotification) {
          (window as any).addNotification({
            title: "Report Generated Successfully",
            description: `${format.toUpperCase()} report has been generated and is ready for download.`,
            type: "success"
          });
        }

        if (onReportGenerated) {
          onReportGenerated(completeReportData);
        }
      } else {
        // Fallback: Generate JSON report if backend is unavailable
        const jsonData = JSON.stringify(completeReportData, null, 2);
        const blob = new Blob([jsonData], { type: 'application/json' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `fraud_report_${completeReportData.caseId}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error('Error generating report:', error);
      // For demo purposes, create a mock download
      const mockData = JSON.stringify(reportData, null, 2);
      const blob = new Blob([mockData], { type: 'application/json' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `fraud_report_${reportData.caseId}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card className="shadow-card">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-primary" />
            Generate Fraud Report
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Case Information */}
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <FileText className="h-4 w-4 text-muted-foreground" />
              <Label className="text-sm font-medium">Case ID: {reportData.caseId}</Label>
            </div>
          </div>

          <Separator />

          {/* Reporter Information */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <User className="h-4 w-4" />
              Reporter Information
            </h3>
            
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="anonymous"
                checked={reportData.reporterInfo?.anonymous}
                onChange={(e) => handleInputChange('anonymous', e.target.checked, 'reporterInfo')}
                className="rounded border-gray-300"
              />
              <Label htmlFor="anonymous">Report anonymously</Label>
            </div>

            {!reportData.reporterInfo?.anonymous && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="name">Full Name</Label>
                  <Input
                    id="name"
                    placeholder="Enter your full name"
                    value={reportData.reporterInfo?.name || ''}
                    onChange={(e) => handleInputChange('name', e.target.value, 'reporterInfo')}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="email">Email Address</Label>
                  <Input
                    id="email"
                    type="email"
                    placeholder="Enter your email"
                    value={reportData.reporterInfo?.email || ''}
                    onChange={(e) => handleInputChange('email', e.target.value, 'reporterInfo')}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="phone">Phone Number</Label>
                  <Input
                    id="phone"
                    placeholder="Enter your phone number"
                    value={reportData.reporterInfo?.phone || ''}
                    onChange={(e) => handleInputChange('phone', e.target.value, 'reporterInfo')}
                  />
                </div>
              </div>
            )}
          </div>

          <Separator />

          {/* Incident Details */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" />
              Incident Details
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label htmlFor="type">Fraud Type</Label>
                <Select
                  value={reportData.incidentDetails?.type}
                  onValueChange={(value) => handleInputChange('type', value, 'incidentDetails')}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select fraud type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="SMS">SMS/Text Message</SelectItem>
                    <SelectItem value="Email">Email Phishing</SelectItem>
                    <SelectItem value="Call">Phone Call</SelectItem>
                    <SelectItem value="Video">Video Call/Deepfake</SelectItem>
                    <SelectItem value="Website">Malicious Website</SelectItem>
                    <SelectItem value="Social Media">Social Media Scam</SelectItem>
                    <SelectItem value="Other">Other</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="date">Date of Incident</Label>
                <Input
                  id="date"
                  type="date"
                  value={reportData.incidentDetails?.date}
                  onChange={(e) => handleInputChange('date', e.target.value, 'incidentDetails')}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="time">Time of Incident</Label>
                <Input
                  id="time"
                  type="time"
                  value={reportData.incidentDetails?.time}
                  onChange={(e) => handleInputChange('time', e.target.value, 'incidentDetails')}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="amount">Amount Involved (if any)</Label>
                <Input
                  id="amount"
                  placeholder="₹ 0.00"
                  value={reportData.incidentDetails?.amount || ''}
                  onChange={(e) => handleInputChange('amount', e.target.value, 'incidentDetails')}
                />
                <p className="text-sm text-muted-foreground">Amount Lost: N/A</p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="fraudsterContact">Fraudster Contact</Label>
                <Input
                  id="fraudsterContact"
                  placeholder="Phone/Email/Username"
                  value={reportData.incidentDetails?.fraudsterContact || ''}
                  onChange={(e) => handleInputChange('fraudsterContact', e.target.value, 'incidentDetails')}
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="description">Detailed Description</Label>
              <Textarea
                id="description"
                placeholder="Describe the incident in detail..."
                rows={4}
                value={reportData.incidentDetails?.description}
                onChange={(e) => handleInputChange('description', e.target.value, 'incidentDetails')}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="evidence">Evidence Links (Screenshots, URLs, etc.)</Label>
              <Textarea
                id="evidence"
                placeholder="Paste links to evidence (one per line)"
                rows={3}
                value={reportData.incidentDetails?.evidenceLinks?.join('\n') || ''}
                onChange={(e) => handleInputChange('evidenceLinks', e.target.value.split('\n').filter(Boolean), 'incidentDetails')}
              />
            </div>
          </div>

          <Separator />

          {/* AI Analysis Preview */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold">AI Analysis Preview</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card className="p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium">Risk Score</span>
                  <Badge variant={reportData.aiAnalysis?.riskScore! > 70 ? 'destructive' : reportData.aiAnalysis?.riskScore! > 40 ? 'default' : 'secondary'}>
                    {reportData.aiAnalysis?.riskScore}%
                  </Badge>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full transition-all duration-300" 
                    style={{ width: `${reportData.aiAnalysis?.riskScore}%` }}
                  />
                </div>
              </Card>

              <Card className="p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium">Confidence</span>
                  <Badge variant="outline">{reportData.aiAnalysis?.confidence}%</Badge>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-green-500 h-2 rounded-full transition-all duration-300" 
                    style={{ width: `${reportData.aiAnalysis?.confidence}%` }}
                  />
                </div>
              </Card>
            </div>

            {reportData.aiAnalysis?.flaggedKeywords && reportData.aiAnalysis.flaggedKeywords.length > 0 && (
              <div>
                <Label className="text-sm font-medium mb-2 block">Flagged Keywords</Label>
                <div className="flex flex-wrap gap-2">
                  {reportData.aiAnalysis.flaggedKeywords.map((keyword, index) => (
                    <Badge key={index} variant="outline" className="text-xs">
                      {keyword}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </div>

          <Separator />

          {/* Generate Report Buttons */}
          <div className="flex flex-col sm:flex-row gap-4">
            <Button
              onClick={() => handleGenerateReport('pdf')}
              disabled={isGenerating}
              className="flex-1 hover-lift"
            >
              {isGenerating ? "Generating..." : <Download className="h-4 w-4 mr-2" />}
              Generate PDF Report
            </Button>

            <Button
              variant="outline"
              onClick={() => handleGenerateReport('docx')}
              disabled={isGenerating}
              className="flex-1 hover-lift"
            >
              {isGenerating ? "Generating..." : <Download className="h-4 w-4 mr-2" />}
              Generate Word Document
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
