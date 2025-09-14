import { useState } from 'react';
import { Outlet, NavLink, useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { ThemeToggle } from '@/components/ThemeToggle';
import { NotificationCenter } from '@/components/NotificationCenter';
import AlertSystem from '@/components/AlertSystem';
import { cn } from '@/lib/utils';
import {
  Home,
  Shield,
  FileText,
  GraduationCap,
  Settings,
  Menu,
  X,
  Scale,
  AlertTriangle,
  BookOpen,
  Upload,
  UserCog,
  Brain
} from 'lucide-react';

const navigation = [
  { name: 'Dashboard', href: '/', icon: Home },
  { name: 'Detected Scams', href: '/scams', icon: AlertTriangle },
  { name: 'Reports', href: '/reports', icon: FileText },
  { name: 'Upload Content', href: '/upload', icon: Upload },
  { name: 'AI Analysis', href: '/analysis', icon: Brain },
  { name: 'Admin Dashboard', href: '/admin', icon: UserCog },
  { name: 'Legal Info', href: '/legal', icon: Scale },
  { name: 'Education', href: '/education', icon: BookOpen },
  { name: 'Settings', href: '/settings', icon: Settings },
];

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-background">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 lg:hidden z-40"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <div className={cn(
        "fixed inset-y-0 left-0 z-50 w-64 bg-card border-r transform transition-transform lg:translate-x-0",
        sidebarOpen ? "translate-x-0" : "-translate-x-full"
      )}>
        <div className="flex h-16 items-center justify-between px-6 border-b">
          <div className="flex items-center gap-2">
            <div className="relative">
              <Shield className="h-8 w-8 text-primary pulse-glow" />
              <div className="absolute inset-0 h-8 w-8 bg-primary/20 rounded-full blur-sm animate-pulse" />
            </div>
            <span className="text-xl font-bold gradient-text text-shadow">
              ScamGuard
            </span>
          </div>
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="h-5 w-5" />
          </Button>
        </div>
        
        <nav className="mt-6 px-4">
          <ul className="space-y-2">
            {navigation.map((item) => (
              <li key={item.name}>
                <NavLink
                  to={item.href}
                  className={({ isActive }) =>
                    cn(
                      "flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-300 hover-lift",
                      isActive
                        ? "bg-gradient-to-r from-primary to-primary-glow text-primary-foreground shadow-lg"
                        : "text-muted-foreground hover:text-foreground hover:bg-accent/50 hover:shadow-md"
                    )
                  }
                  onClick={() => setSidebarOpen(false)}
                >
                  <item.icon className="h-5 w-5 transition-transform duration-300" />
                  {item.name}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      </div>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top navigation */}
        <header className="h-16 border-b bg-card px-6 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </Button>
            <h1 className="text-2xl font-semibold">Digital Fraud Detection System</h1>
          </div>
          
          <div className="flex items-center gap-2">
            <NotificationCenter />
            <ThemeToggle />
          </div>
        </header>

        {/* Page content */}
        <main className="p-6">
          <Outlet />
        </main>
      </div>

      {/* Alert System */}
      <AlertSystem userId="current_user" />
    </div>
  );
}