import { Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import InternalDashboard from './pages/InternalDashboard';
import SalesDashboard from './pages/SalesDashboard';
import AdvertiserDashboard from './pages/AdvertiserDashboard';
import SystemHealthDashboard from './pages/SystemHealthDashboard';
import PrivateRoute from './components/PrivateRoute';
import DashboardLayout from './layouts/DashboardLayout';

function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<Login />} />

        {/* Protected Routes */}
        <Route element={<PrivateRoute />}>
          <Route element={<DashboardLayout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/internal" element={<InternalDashboard />} />
            <Route path="/sales" element={<SalesDashboard />} />
            <Route path="/advertiser" element={<AdvertiserDashboard />} />
            <Route path="/system-health" element={<SystemHealthDashboard />} />
          </Route>
        </Route>
      </Routes>
    </AuthProvider>
  );
}

export default App;
