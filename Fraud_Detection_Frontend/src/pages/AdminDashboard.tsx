import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { 
  Users, 
  FileText, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  TrendingUp,
  Eye,
  Shield,
  BarChart3
} from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

interface DashboardStats {
  total_uploads: number;
  pending_uploads: number;
  processed_uploads: number;
  flagged_uploads: number;
  total_users: number;
  active_users: number;
  safe_predictions: number;
  suspicious_predictions: number;
  fraudulent_predictions: number;
  pending_reviews: number;
  recent_uploads: Array<{
    id: number;
    title: string;
    username: string;
    upload_type: string;
    ml_prediction: string;
    created_at: string;
  }>;
}

interface Upload {
  id: number;
  user_id: number;
  username: string;
  title: string;
  description?: string;
  upload_type: string;
  status: string;
  text_content?: string;
  file_name?: string;
  ml_prediction?: string;
  ml_confidence?: string;
  ml_risk_level?: string;
  admin_reviewed: boolean;
  admin_decision?: string;
  admin_notes?: string;
  created_at: string;
}

interface User {
  id: number;
  username: string;
  email: string;
  full_name?: string;
  role: string;
  is_active: boolean;
  created_at: string;
  total_uploads: number;
  flagged_uploads: number;
}

export default function AdminDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [uploads, setUploads] = useState<Upload[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [selectedUpload, setSelectedUpload] = useState<Upload | null>(null);
  const [reviewData, setReviewData] = useState({
    decision: '',
    notes: ''
  });
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [authData, setAuthData] = useState({
    username: '',
    password: ''
  });
  const [filterStatus, setFilterStatus] = useState('all');
  const [isLoading, setIsLoading] = useState(false);
  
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
        if (data.user.role !== 'admin') {
          toast({
            title: "Access Denied",
            description: "Admin access required",
            variant: "destructive",
          });
          return;
        }
        
        localStorage.setItem('admin_token', data.access_token);
        localStorage.setItem('admin_user', JSON.stringify(data.user));
        setIsLoggedIn(true);
        toast({
          title: "Admin Login Successful",
          description: `Welcome, ${data.user.username}!`,
        });
        fetchDashboardData();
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

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('admin_token');
      const [statsRes, uploadsRes, usersRes] = await Promise.all([
        fetch('http://localhost:8001/admin/dashboard/stats', {
          headers: { 'Authorization': `Bearer ${token}` }
        }),
        fetch(`http://localhost:8001/admin/uploads${filterStatus !== 'all' ? `?status=${filterStatus}` : ''}`, {
          headers: { 'Authorization': `Bearer ${token}` }
        }),
        fetch('http://localhost:8001/admin/users', {
          headers: { 'Authorization': `Bearer ${token}` }
        })
      ]);

      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setStats(statsData);
      }

      if (uploadsRes.ok) {
        const uploadsData = await uploadsRes.json();
        setUploads(uploadsData.uploads);
      }

      if (usersRes.ok) {
        const usersData = await usersRes.json();
        setUsers(usersData.users);
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    }
  };

  const handleReviewUpload = async (uploadId: number) => {
    if (!reviewData.decision) {
      toast({
        title: "Error",
        description: "Please select a decision",
        variant: "destructive",
      });
      return;
    }

    setIsLoading(true);
    try {
      const token = localStorage.getItem('admin_token');
      const response = await fetch(`http://localhost:8001/admin/uploads/${uploadId}/review`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(reviewData),
      });

      if (response.ok) {
        toast({
          title: "Review Submitted",
          description: "Upload has been reviewed successfully",
        });
        setSelectedUpload(null);
        setReviewData({ decision: '', notes: '' });
        fetchDashboardData();
      } else {
        const error = await response.json();
        toast({
          title: "Review Failed",
          description: error.detail,
          variant: "destructive",
        });
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to submit review",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const toggleUserStatus = async (userId: number, currentStatus: boolean) => {
    try {
      const token = localStorage.getItem('admin_token');
      const response = await fetch(`http://localhost:8001/admin/users/${userId}/status`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ is_active: !currentStatus }),
      });

      if (response.ok) {
        toast({
          title: "User Status Updated",
          description: `User ${!currentStatus ? 'activated' : 'deactivated'} successfully`,
        });
        fetchDashboardData();
      }
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to update user status",
        variant: "destructive",
      });
    }
  };

  const getRiskColor = (riskLevel?: string) => {
    switch (riskLevel) {
      case 'critical': return 'bg-red-100 text-red-800';
      case 'high': return 'bg-orange-100 text-orange-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('admin_token');
    if (token) {
      setIsLoggedIn(true);
      fetchDashboardData();
    }
  }, [filterStatus]);

  if (!isLoggedIn) {
    return (
      <div className="max-w-md mx-auto mt-8">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5" />
              Admin Login
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                value={authData.username}
                onChange={(e) => setAuthData(prev => ({ ...prev, username: e.target.value }))}
                placeholder="Enter admin username"
              />
            </div>
            <div>
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                value={authData.password}
                onChange={(e) => setAuthData(prev => ({ ...prev, password: e.target.value }))}
                placeholder="Enter admin password"
              />
            </div>
            <Button onClick={handleLogin} className="w-full">
              Login as Admin
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold">Admin Dashboard</h2>
          <p className="text-muted-foreground mt-2">
            Monitor user uploads and fraud detection results
          </p>
        </div>
        <Button 
          variant="outline" 
          onClick={() => {
            localStorage.removeItem('admin_token');
            localStorage.removeItem('admin_user');
            setIsLoggedIn(false);
          }}
        >
          Logout
        </Button>
      </div>

      {/* Statistics Cards */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Total Uploads</p>
                  <p className="text-2xl font-bold">{stats.total_uploads}</p>
                </div>
                <FileText className="h-8 w-8 text-blue-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Active Users</p>
                  <p className="text-2xl font-bold">{stats.active_users}</p>
                </div>
                <Users className="h-8 w-8 text-green-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Fraudulent</p>
                  <p className="text-2xl font-bold text-red-600">{stats.fraudulent_predictions}</p>
                </div>
                <AlertTriangle className="h-8 w-8 text-red-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Pending Reviews</p>
                  <p className="text-2xl font-bold text-orange-600">{stats.pending_reviews}</p>
                </div>
                <Clock className="h-8 w-8 text-orange-600" />
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      <Tabs defaultValue="uploads" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="uploads">User Uploads</TabsTrigger>
          <TabsTrigger value="users">User Management</TabsTrigger>
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>

        <TabsContent value="uploads" className="space-y-6 mt-6">
          <div className="flex items-center gap-4">
            <Label>Filter by Status:</Label>
            <Select value={filterStatus} onValueChange={setFilterStatus}>
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Uploads</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="flagged">Flagged</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>User Uploads</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {uploads.map((upload) => (
                  <div key={upload.id} className="border rounded-lg p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="font-semibold">{upload.title}</h3>
                          <Badge variant="outline">{upload.upload_type}</Badge>
                          {upload.ml_prediction && (
                            <Badge className={getRiskColor(upload.ml_risk_level)}>
                              {upload.ml_prediction}
                            </Badge>
                          )}
                        </div>
                        
                        <div className="grid grid-cols-2 gap-4 text-sm text-muted-foreground">
                          <div>User: {upload.username}</div>
                          <div>Status: {upload.status}</div>
                          <div>Uploaded: {new Date(upload.created_at).toLocaleDateString()}</div>
                          <div>Reviewed: {upload.admin_reviewed ? 'Yes' : 'No'}</div>
                        </div>

                        {upload.text_content && (
                          <div className="mt-2 p-2 bg-gray-50 rounded text-sm">
                            <strong>Content:</strong> {upload.text_content.substring(0, 200)}
                            {upload.text_content.length > 200 && '...'}
                          </div>
                        )}
                      </div>
                      
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => setSelectedUpload(upload)}
                        >
                          <Eye className="h-4 w-4 mr-1" />
                          Review
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="users" className="space-y-6 mt-6">
          <Card>
            <CardHeader>
              <CardTitle>User Management</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {users.map((user) => (
                  <div key={user.id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="font-semibold">{user.username}</h3>
                        <Badge variant={user.role === 'admin' ? 'default' : 'secondary'}>
                          {user.role}
                        </Badge>
                        <Badge variant={user.is_active ? 'default' : 'destructive'}>
                          {user.is_active ? 'Active' : 'Inactive'}
                        </Badge>
                      </div>
                      <div className="text-sm text-muted-foreground">
                        <div>Email: {user.email}</div>
                        <div>Uploads: {user.total_uploads} | Flagged: {user.flagged_uploads}</div>
                        <div>Joined: {new Date(user.created_at).toLocaleDateString()}</div>
                      </div>
                    </div>
                    
                    {user.role !== 'admin' && (
                      <Button
                        size="sm"
                        variant={user.is_active ? 'destructive' : 'default'}
                        onClick={() => toggleUserStatus(user.id, user.is_active)}
                      >
                        {user.is_active ? 'Deactivate' : 'Activate'}
                      </Button>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="analytics" className="space-y-6 mt-6">
          {stats && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5" />
                    ML Predictions
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <span>Safe</span>
                      <div className="flex items-center gap-2">
                        <div className="w-32 bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-green-600 h-2 rounded-full" 
                            style={{ 
                              width: `${(stats.safe_predictions / (stats.safe_predictions + stats.suspicious_predictions + stats.fraudulent_predictions)) * 100}%` 
                            }}
                          ></div>
                        </div>
                        <span className="text-sm font-medium">{stats.safe_predictions}</span>
                      </div>
                    </div>
                    
                    <div className="flex justify-between items-center">
                      <span>Suspicious</span>
                      <div className="flex items-center gap-2">
                        <div className="w-32 bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-yellow-600 h-2 rounded-full" 
                            style={{ 
                              width: `${(stats.suspicious_predictions / (stats.safe_predictions + stats.suspicious_predictions + stats.fraudulent_predictions)) * 100}%` 
                            }}
                          ></div>
                        </div>
                        <span className="text-sm font-medium">{stats.suspicious_predictions}</span>
                      </div>
                    </div>
                    
                    <div className="flex justify-between items-center">
                      <span>Fraudulent</span>
                      <div className="flex items-center gap-2">
                        <div className="w-32 bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-red-600 h-2 rounded-full" 
                            style={{ 
                              width: `${(stats.fraudulent_predictions / (stats.safe_predictions + stats.suspicious_predictions + stats.fraudulent_predictions)) * 100}%` 
                            }}
                          ></div>
                        </div>
                        <span className="text-sm font-medium">{stats.fraudulent_predictions}</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Recent Activity</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {stats.recent_uploads.map((upload) => (
                      <div key={upload.id} className="flex items-center justify-between text-sm">
                        <div>
                          <div className="font-medium">{upload.title}</div>
                          <div className="text-muted-foreground">by {upload.username}</div>
                        </div>
                        <div className="text-right">
                          <Badge className={getRiskColor(upload.ml_prediction)}>
                            {upload.ml_prediction}
                          </Badge>
                          <div className="text-xs text-muted-foreground mt-1">
                            {new Date(upload.created_at).toLocaleDateString()}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>
      </Tabs>

      {/* Review Modal */}
      {selectedUpload && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <Card className="w-full max-w-2xl max-h-[90vh] overflow-y-auto">
            <CardHeader>
              <CardTitle>Review Upload: {selectedUpload.title}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div><strong>User:</strong> {selectedUpload.username}</div>
                <div><strong>Type:</strong> {selectedUpload.upload_type}</div>
                <div><strong>Status:</strong> {selectedUpload.status}</div>
                <div><strong>ML Prediction:</strong> {selectedUpload.ml_prediction || 'N/A'}</div>
                <div><strong>Risk Level:</strong> {selectedUpload.ml_risk_level || 'N/A'}</div>
                <div><strong>Confidence:</strong> {selectedUpload.ml_confidence ? `${(parseFloat(selectedUpload.ml_confidence) * 100).toFixed(1)}%` : 'N/A'}</div>
              </div>

              {selectedUpload.text_content && (
                <div>
                  <Label>Content:</Label>
                  <div className="p-3 bg-gray-50 rounded text-sm max-h-40 overflow-y-auto">
                    {selectedUpload.text_content}
                  </div>
                </div>
              )}

              {selectedUpload.file_name && (
                <div>
                  <Label>File:</Label>
                  <p className="text-sm">{selectedUpload.file_name}</p>
                </div>
              )}

              <div>
                <Label>Admin Decision *</Label>
                <Select value={reviewData.decision} onValueChange={(value) => setReviewData(prev => ({ ...prev, decision: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select decision" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="approved">Approved</SelectItem>
                    <SelectItem value="rejected">Rejected</SelectItem>
                    <SelectItem value="flagged">Flagged for Investigation</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label>Notes</Label>
                <Textarea
                  value={reviewData.notes}
                  onChange={(e) => setReviewData(prev => ({ ...prev, notes: e.target.value }))}
                  placeholder="Add review notes..."
                  rows={3}
                />
              </div>

              <div className="flex gap-2 justify-end">
                <Button variant="outline" onClick={() => setSelectedUpload(null)}>
                  Cancel
                </Button>
                <Button 
                  onClick={() => handleReviewUpload(selectedUpload.id)}
                  disabled={isLoading || !reviewData.decision}
                >
                  {isLoading ? 'Submitting...' : 'Submit Review'}
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
