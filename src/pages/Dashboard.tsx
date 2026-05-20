import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import type { LucideIcon } from 'lucide-react';
import {
  LayoutDashboard,
  Settings,
  CreditCard,
  Phone,
  FileText,
  FileCheck,
} from 'lucide-react';
import { BillingSection } from '../components/BillingSection';
import { useAuth } from '../context/AuthContext';
import { getContractStats } from '../services/contractApi';

type DashboardTab = 'overview' | 'billing' | 'calls' | 'documents' | 'settings';

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState<DashboardTab>('overview');
  const { user } = useAuth();
  const firmId = user?.firm_id != null ? String(user.firm_id) : '';
  const [contractStats, setContractStats] = useState({
    reviewed_this_month: 0,
    high_risk_this_month: 0,
  });

  useEffect(() => {
    if (!firmId) return;
    getContractStats(firmId)
      .then(setContractStats)
      .catch(() => setContractStats({ reviewed_this_month: 0, high_risk_this_month: 0 }));
  }, [firmId]);

  const tabs: { id: DashboardTab; label: string; icon: LucideIcon }[] = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'billing', label: 'Billing', icon: CreditCard },
    { id: 'calls', label: 'Call Logs', icon: Phone },
    { id: 'documents', label: 'Documents', icon: FileText },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <div className="min-h-screen bg-slate-50">
      <div className="fixed left-0 top-0 h-full w-64 bg-slate-900 text-white p-6">
        <div className="mb-8">
          <h1 className="text-2xl font-bold">AttorneyAI</h1>
          <p className="text-slate-400 text-sm">Law Firm Dashboard</p>
        </div>
        <div className="mb-4 pb-4 border-b border-slate-700 space-y-2">
          <Link
            to="/voice-intake"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-slate-300 hover:bg-slate-800 transition-all"
          >
            <Phone className="w-5 h-5" />
            <span>Voice Intake</span>
          </Link>
          <Link
            to="/contract-review"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-slate-300 hover:bg-slate-800 transition-all"
          >
            <FileCheck className="w-5 h-5" />
            <span>Contract Review</span>
          </Link>
        </div>
        <nav className="space-y-2">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                  activeTab === tab.id
                    ? 'bg-amber-400 text-slate-900 font-semibold'
                    : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      <div className="ml-64 p-8">
        <div className="max-w-6xl mx-auto">
          {activeTab === 'overview' && (
            <div>
              <h2 className="text-3xl font-bold text-slate-900 mb-6">Overview</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                  <div className="text-sm text-slate-600 mb-2">Contracts Reviewed This Month</div>
                  <div className="text-3xl font-bold text-slate-900">
                    {contractStats.reviewed_this_month}
                  </div>
                </div>
                <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                  <div className="text-sm text-slate-600 mb-2">High Risk Flagged</div>
                  <div className="text-3xl font-bold text-red-700">{contractStats.high_risk_this_month}</div>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                  <div className="text-sm text-slate-600 mb-2">Total Calls Today</div>
                  <div className="text-3xl font-bold text-slate-900">0</div>
                </div>
                <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                  <div className="text-sm text-slate-600 mb-2">Qualified Leads</div>
                  <div className="text-3xl font-bold text-slate-900">0</div>
                </div>
                <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                  <div className="text-sm text-slate-600 mb-2">Booked Consultations</div>
                  <div className="text-3xl font-bold text-slate-900">0</div>
                </div>
              </div>
              <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                <p className="text-slate-600">
                  <Link to="/contract-review" className="text-[#0A2540] font-semibold hover:underline">
                    Upload a contract
                  </Link>{' '}
                  for UAE &amp; DIFC law risk analysis.
                </p>
              </div>
            </div>
          )}

          {activeTab === 'billing' && (
            <div>
              <h2 className="text-3xl font-bold text-slate-900 mb-6">Billing & Subscription</h2>
              <BillingSection />
            </div>
          )}

          {activeTab === 'calls' && (
            <div>
              <h2 className="text-3xl font-bold text-slate-900 mb-6">Call Logs</h2>
              <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                <p className="text-slate-600">Call logs coming soon...</p>
              </div>
            </div>
          )}

          {activeTab === 'documents' && (
            <div>
              <h2 className="text-3xl font-bold text-slate-900 mb-6">Knowledge Base</h2>
              <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                <p className="text-slate-600">Document management coming soon...</p>
              </div>
            </div>
          )}

          {activeTab === 'settings' && (
            <div>
              <h2 className="text-3xl font-bold text-slate-900 mb-6">Settings</h2>
              <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
                <p className="text-slate-600">Settings coming soon...</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
