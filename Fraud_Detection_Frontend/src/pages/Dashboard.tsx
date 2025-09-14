import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, Area, AreaChart } from 'recharts';
import { AlertTriangle, Shield, TrendingUp, Users, RefreshCw, Eye, EyeOff } from 'lucide-react';
import { DashboardSkeleton } from '@/components/LoadingStates';

const scamsByChannel = [
  { name: 'SMS', value: 45, color: '#ef4444' },
  { name: 'Email', value: 30, color: '#f97316' },
  { name: 'Phone', value: 20, color: '#eab308' },
  { name: 'Video Call', value: 5, color: '#dc2626' },
];

const riskyKeywords = [
  { keyword: 'Urgent Action Required', count: 124 },
  { keyword: 'Verify Account', count: 89 },
  { keyword: 'Suspended', count: 76 },
  { keyword: 'Click Here', count: 65 },
  { keyword: 'Limited Time', count: 54 },
];

const monthlyTrends = [
  { month: 'Jan', scams: 120 },
  { month: 'Feb', scams: 145 },
  { month: 'Mar', scams: 167 },
  { month: 'Apr', scams: 189 },
  { month: 'May', scams: 234 },
  { month: 'Jun', scams: 198 },
];

const stats = [
  {
    title: 'Total Scams Blocked',
    value: '1,247',
    change: '+12%',
    icon: Shield,
    color: 'text-success',
  },
  {
    title: 'Active Threats',
    value: '23',
    change: '-8%',
    icon: AlertTriangle,
    color: 'text-destructive',
  },
  {
    title: 'Protected Users',
    value: '8,432',
    change: '+24%',
    icon: Users,
    color: 'text-primary',
  },
  {
    title: 'Detection Rate',
    value: '97.8%',
    change: '+2.1%',
    icon: TrendingUp,
    color: 'text-success',
  },
];

export default function Dashboard() {
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [showDetails, setShowDetails] = useState(true);

  useEffect(() => {
    // Simulate initial loading
    const timer = setTimeout(() => setIsLoading(false), 1500);
    return () => clearTimeout(timer);
  }, []);

  const handleRefresh = async () => {
    setIsRefreshing(true);
    // Simulate data refresh
    await new Promise(resolve => setTimeout(resolve, 1000));
    setIsRefreshing(false);
  };

  if (isLoading) {
    return <DashboardSkeleton />;
  }

  return (
    <div className="space-y-6 fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold gradient-text">Security Dashboard</h2>
          <p className="text-muted-foreground mt-2">
            Monitor and analyze fraud detection across all channels
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowDetails(!showDetails)}
            className="hover-lift"
          >
            {showDetails ? <EyeOff className="h-4 w-4 mr-2" /> : <Eye className="h-4 w-4 mr-2" />}
            {showDetails ? 'Hide Details' : 'Show Details'}
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleRefresh}
            disabled={isRefreshing}
            className="hover-lift"
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${isRefreshing ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat, index) => (
          <Card key={stat.title} className="shadow-card hover-lift slide-in-up" style={{ animationDelay: `${index * 100}ms` }}>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.title}</p>
                  <p className="text-2xl font-bold">{stat.value}</p>
                  {showDetails && (
                    <p className={`text-sm ${stat.color} transition-all duration-300`}>
                      {stat.change} from last month
                    </p>
                  )}
                </div>
                <div className="relative">
                  <stat.icon className={`h-8 w-8 ${stat.color} transition-transform duration-300 hover:scale-110`} />
                  <div className={`absolute inset-0 h-8 w-8 ${stat.color.replace('text-', 'bg-')}/10 rounded-full blur-sm animate-pulse`} />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Scams by Channel - Enhanced Pie Chart */}
        <Card className="shadow-card hover-lift">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2">
              <div className="h-2 w-2 bg-primary rounded-full pulse-glow" />
              Scams by Channel
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={scamsByChannel}
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  innerRadius={40}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${value}%`}
                  animationBegin={0}
                  animationDuration={800}
                >
                  {scamsByChannel.map((entry, index) => (
                    <Cell 
                      key={`cell-${index}`} 
                      fill={entry.color}
                      stroke={entry.color}
                      strokeWidth={2}
                    />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{
                    backgroundColor: 'hsl(var(--card))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Top Risky Keywords - Enhanced Bar Chart */}
        <Card className="shadow-card hover-lift">
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center gap-2">
              <div className="h-2 w-2 bg-destructive rounded-full pulse-glow" />
              Top Risky Keywords
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={riskyKeywords} layout="horizontal">
                <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                <XAxis type="number" />
                <YAxis dataKey="keyword" type="category" width={120} fontSize={12} />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: 'hsl(var(--card))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                  }}
                />
                <Bar 
                  dataKey="count" 
                  fill="hsl(var(--destructive))"
                  radius={[0, 4, 4, 0]}
                  animationDuration={800}
                />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Monthly Trends - Enhanced Area Chart */}
      <Card className="shadow-card hover-lift">
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2">
            <div className="h-2 w-2 bg-primary rounded-full pulse-glow" />
            Monthly Scam Detection Trends
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={monthlyTrends}>
              <defs>
                <linearGradient id="colorScams" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip 
                contentStyle={{
                  backgroundColor: 'hsl(var(--card))',
                  border: '1px solid hsl(var(--border))',
                  borderRadius: '8px',
                  boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                }}
              />
              <Area
                type="monotone"
                dataKey="scams"
                stroke="hsl(var(--primary))"
                strokeWidth={3}
                fill="url(#colorScams)"
                dot={{ fill: "hsl(var(--primary))", strokeWidth: 2, r: 6 }}
                activeDot={{ r: 8, stroke: "hsl(var(--primary))", strokeWidth: 2 }}
                animationDuration={1000}
              />
            </AreaChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}