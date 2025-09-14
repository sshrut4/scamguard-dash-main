import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Upload, Send, FileText, Image, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface Upload {
  id: number;
  title: string;
  description?: string;
  upload_type: string;
  status: string;
  ml_prediction?: string;
  ml_confidence?: string;
  ml_risk_level?: string;
  created_at: string;
  file_name?: string;
}

export default function UserUpload() {
  const [textData, setTextData] = useState({
    title: '',
    description: '',
    text_content: ''
  });
  
  const [fileData, setFileData] = useState({
    title: '',
    description: '',
    file: null as File | null
  });
  
  const [uploads, setUploads] = useState<Upload[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [authData, setAuthData] = useState({
    username: '',
    password: ''
  });
  
  const { toast } = useToast();

  const handleLogin = async () => {
    try {
      const response = await fetch('http://localhost:8001/users/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(authData),
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        setIsLoggedIn(true);
        toast({
          title: "Login Successful",
          description: `Welcome back, ${data.user.username}!`,
        });
        fetchUploads();
      } else {
        const error = await response.json();
        toast({
          title: "Login Failed",
          description: error.detail,
          variant: "destructive",
        });
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to connect to server",
        variant: "destructive",
      });
    }
  };

  const handleRegister = async (e?: React.MouseEvent) => {
    e?.preventDefault();
    
    console.log('Register button clicked!');
    console.log('Current authData:', authData);
    
    if (!authData.username || !authData.password) {
      console.log('Missing username or password');
      toast({
        title: "Registration Failed",
        description: "Please enter both username and password",
        variant: "destructive",
      });
      return;
    }

    if (authData.username.length < 3) {
      console.log('Username too short');
      toast({
        title: "Registration Failed",
        description: "Username must be at least 3 characters long",
        variant: "destructive",
      });
      return;
    }

    if (authData.password.length < 6) {
      console.log('Password too short');
      toast({
        title: "Registration Failed",
        description: "Password must be at least 6 characters long",
        variant: "destructive",
      });
      return;
    }

    try {
      console.log('Attempting registration with:', {
        username: authData.username,
        email: `${authData.username}@example.com`,
        full_name: authData.username
      });

      const response = await fetch('http://localhost:8001/users/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: authData.username,
          password: authData.password,
          email: `${authData.username}@example.com`,
          full_name: authData.username
        }),
      });

      console.log('Registration response status:', response.status);
      const responseText = await response.text();
      console.log('Registration response text:', responseText);

      if (response.ok) {
        const data = JSON.parse(responseText);
        toast({
          title: "Registration Successful",
          description: "You can now login with your credentials",
        });
        console.log('Registration successful:', data);
        
        // Clear the form
        setAuthData({ username: '', password: '' });
      } else {
        let errorMessage = "Registration failed";
        try {
          const error = JSON.parse(responseText);
          errorMessage = error.detail || errorMessage;
        } catch (e) {
          errorMessage = responseText || errorMessage;
        }
        
        toast({
          title: "Registration Failed",
          description: errorMessage,
          variant: "destructive",
        });
        console.error('Registration error:', responseText);
      }
    } catch (error) {
      console.error('Registration network error:', error);
      toast({
        title: "Error",
        description: "Failed to connect to server. Please check if the server is running.",
        variant: "destructive",
      });
    }
  };

  const fetchUploads = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8001/users/uploads', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setUploads(data.uploads);
      }
    } catch (error) {
      console.error('Failed to fetch uploads:', error);
    }
  };

  const handleTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8001/users/upload/text', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(textData),
      });

      if (response.ok) {
        const result = await response.json();
        toast({
          title: "Text Uploaded Successfully",
          description: "Your text has been submitted for analysis",
        });
        
        setTextData({ title: '', description: '', text_content: '' });
        fetchUploads();
      } else {
        const error = await response.json();
        toast({
          title: "Upload Failed",
          description: error.detail,
          variant: "destructive",
        });
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to upload text",
        variant: "destructive",
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleFileSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fileData.file) return;

    setIsSubmitting(true);

    try {
      const token = localStorage.getItem('token');
      const formData = new FormData();
      formData.append('title', fileData.title);
      formData.append('description', fileData.description || '');
      formData.append('file', fileData.file);

      const response = await fetch('http://localhost:8001/users/upload/file', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData,
      });

      if (response.ok) {
        const result = await response.json();
        toast({
          title: "File Uploaded Successfully",
          description: `${result.filename} has been submitted for analysis`,
        });
        
        setFileData({ title: '', description: '', file: null });
        fetchUploads();
      } else {
        const error = await response.json();
        toast({
          title: "Upload Failed",
          description: error.detail,
          variant: "destructive",
        });
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to upload file",
        variant: "destructive",
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const getRiskColor = (riskLevel?: string) => {
    switch (riskLevel) {
      case 'critical': return 'text-red-600 bg-red-50';
      case 'high': return 'text-orange-600 bg-orange-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed': return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'processing': return <Clock className="h-4 w-4 text-blue-600" />;
      case 'failed': return <AlertCircle className="h-4 w-4 text-red-600" />;
      default: return <Clock className="h-4 w-4 text-gray-600" />;
    }
  };

  // Check if user is logged in on component mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      setIsLoggedIn(true);
      fetchUploads();
    }
  }, []);

  if (!isLoggedIn) {
    return (
      <div className="max-w-md mx-auto mt-8">
        <Card>
          <CardHeader>
            <CardTitle>Login to Upload Content</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                value={authData.username}
                onChange={(e) => setAuthData(prev => ({ ...prev, username: e.target.value }))}
                placeholder="Enter username"
              />
            </div>
            <div>
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                value={authData.password}
                onChange={(e) => setAuthData(prev => ({ ...prev, password: e.target.value }))}
                placeholder="Enter password"
              />
            </div>
            <div className="flex gap-2">
              <Button 
                onClick={handleLogin} 
                className="flex-1"
                disabled={!authData.username || !authData.password}
              >
                Login
              </Button>
              <Button 
                onClick={(e) => {
                  console.log('Register button clicked - event handler');
                  handleRegister(e);
                }} 
                variant="outline" 
                className="flex-1"
                disabled={!authData.username || !authData.password}
              >
                Register
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold">Upload Content for Analysis</h2>
          <p className="text-muted-foreground mt-2">
            Submit text or files for fraud detection analysis
          </p>
        </div>
        <Button 
          variant="outline" 
          onClick={() => {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            setIsLoggedIn(false);
          }}
        >
          Logout
        </Button>
      </div>

      <Tabs defaultValue="text" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="text" className="flex items-center gap-2">
            <FileText className="h-4 w-4" />
            Text Upload
          </TabsTrigger>
          <TabsTrigger value="file" className="flex items-center gap-2">
            <Upload className="h-4 w-4" />
            File Upload
          </TabsTrigger>
        </TabsList>

        <TabsContent value="text" className="space-y-6 mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Submit Text for Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleTextSubmit} className="space-y-4">
                <div>
                  <Label htmlFor="text-title">Title *</Label>
                  <Input
                    id="text-title"
                    value={textData.title}
                    onChange={(e) => setTextData(prev => ({ ...prev, title: e.target.value }))}
                    placeholder="Enter a title for your submission"
                    required
                  />
                </div>
                
                <div>
                  <Label htmlFor="text-description">Description</Label>
                  <Input
                    id="text-description"
                    value={textData.description}
                    onChange={(e) => setTextData(prev => ({ ...prev, description: e.target.value }))}
                    placeholder="Optional description"
                  />
                </div>
                
                <div>
                  <Label htmlFor="text-content">Text Content *</Label>
                  <Textarea
                    id="text-content"
                    value={textData.text_content}
                    onChange={(e) => setTextData(prev => ({ ...prev, text_content: e.target.value }))}
                    placeholder="Paste the suspicious text, message, or content here..."
                    rows={6}
                    required
                  />
                </div>
                
                <Button type="submit" disabled={isSubmitting} className="w-full">
                  {isSubmitting ? (
                    <>Analyzing...</>
                  ) : (
                    <>
                      <Send className="h-4 w-4 mr-2" />
                      Submit for Analysis
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="file" className="space-y-6 mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Upload File for Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleFileSubmit} className="space-y-4">
                <div>
                  <Label htmlFor="file-title">Title *</Label>
                  <Input
                    id="file-title"
                    value={fileData.title}
                    onChange={(e) => setFileData(prev => ({ ...prev, title: e.target.value }))}
                    placeholder="Enter a title for your file"
                    required
                  />
                </div>
                
                <div>
                  <Label htmlFor="file-description">Description</Label>
                  <Input
                    id="file-description"
                    value={fileData.description}
                    onChange={(e) => setFileData(prev => ({ ...prev, description: e.target.value }))}
                    placeholder="Optional description"
                  />
                </div>
                
                <div>
                  <Label htmlFor="file-upload">File *</Label>
                  <Input
                    id="file-upload"
                    type="file"
                    onChange={(e) => setFileData(prev => ({ ...prev, file: e.target.files?.[0] || null }))}
                    accept="image/*,.pdf,.doc,.docx,.txt,.mp3,.wav,.mp4"
                    required
                  />
                  <p className="text-sm text-muted-foreground mt-1">
                    Supported: Images, Documents, Audio, Video files
                  </p>
                </div>
                
                <Button type="submit" disabled={isSubmitting || !fileData.file} className="w-full">
                  {isSubmitting ? (
                    <>Uploading...</>
                  ) : (
                    <>
                      <Upload className="h-4 w-4 mr-2" />
                      Upload File
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* User's Uploads */}
      <Card>
        <CardHeader>
          <CardTitle>Your Submissions</CardTitle>
        </CardHeader>
        <CardContent>
          {uploads.length === 0 ? (
            <p className="text-muted-foreground text-center py-8">
              No submissions yet. Upload some content to get started!
            </p>
          ) : (
            <div className="space-y-4">
              {uploads.map((upload) => (
                <div key={upload.id} className="border rounded-lg p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <h3 className="font-semibold">{upload.title}</h3>
                        {getStatusIcon(upload.status)}
                        <span className="text-sm text-muted-foreground">
                          {upload.upload_type}
                        </span>
                      </div>
                      
                      {upload.description && (
                        <p className="text-sm text-muted-foreground mb-2">
                          {upload.description}
                        </p>
                      )}
                      
                      {upload.file_name && (
                        <p className="text-sm text-muted-foreground mb-2">
                          File: {upload.file_name}
                        </p>
                      )}
                      
                      <div className="flex items-center gap-4 text-sm">
                        <span>Status: {upload.status}</span>
                        <span>Uploaded: {new Date(upload.created_at).toLocaleDateString()}</span>
                      </div>
                    </div>
                    
                    <div className="text-right">
                      {upload.ml_prediction && (
                        <div className="space-y-1">
                          <div className={`px-2 py-1 rounded text-xs font-medium ${getRiskColor(upload.ml_risk_level)}`}>
                            {upload.ml_prediction.toUpperCase()}
                          </div>
                          {upload.ml_confidence && (
                            <div className="text-xs text-muted-foreground">
                              Confidence: {(parseFloat(upload.ml_confidence) * 100).toFixed(1)}%
                            </div>
                          )}
                          {upload.ml_risk_level && (
                            <div className="text-xs text-muted-foreground">
                              Risk: {upload.ml_risk_level}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
