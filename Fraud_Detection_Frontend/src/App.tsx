// import { Toaster } from "@/components/ui/toaster";
// import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ThemeProvider } from "next-themes";
import { Layout } from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DetectedScams from "./pages/DetectedScams";
import Reports from "./pages/Reports";
import UserUpload from "./pages/UserUpload";
import AdminDashboard from "./pages/AdminDashboard";
import LegalConsequences from "./pages/LegalConsequences";
import Education from "./pages/Education";
import Settings from "./pages/Settings";
import Analysis from "./pages/Analysis";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <ThemeProvider
      attribute="class"
      defaultTheme="system"
      enableSystem
      disableTransitionOnChange
    >
      <TooltipProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Layout />}>
              <Route index element={<Dashboard />} />
              <Route path="scams" element={<DetectedScams />} />
              <Route path="reports" element={<Reports />} />
              <Route path="upload" element={<UserUpload />} />
              <Route path="analysis" element={<Analysis />} />
              <Route path="admin" element={<AdminDashboard />} />
              <Route path="legal" element={<LegalConsequences />} />
              <Route path="education" element={<Education />} />
              <Route path="settings" element={<Settings />} />
            </Route>
            {/* ADD ALL CUSTOM ROUTES ABOVE THE CATCH-ALL "*" ROUTE */}
            <Route path="*" element={<NotFound />} />
          </Routes>
        </BrowserRouter>
      </TooltipProvider>
    </ThemeProvider>
  </QueryClientProvider>
);

export default App;
