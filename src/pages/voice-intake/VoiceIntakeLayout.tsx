import { NavLink, Link, Outlet } from 'react-router-dom';
import { BarChart3, LayoutDashboard, Phone } from 'lucide-react';

const tabClass = ({ isActive }: { isActive: boolean }) =>
  `flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
    isActive ? 'bg-amber-400 text-slate-900' : 'text-slate-300 hover:bg-slate-800'
  }`;

export default function VoiceIntakeLayout() {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <header className="shrink-0 bg-slate-900 text-white px-6 py-3 flex flex-wrap items-center gap-4 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <Phone className="w-5 h-5 text-amber-400" />
          <span className="font-semibold">Voice Intake</span>
        </div>
        <nav className="flex items-center gap-2">
          <NavLink to="/voice-intake" end className={tabClass}>
            <Phone className="w-4 h-4" />
            Live pipeline
          </NavLink>
          <NavLink to="/voice-intake/analytics" className={tabClass}>
            <BarChart3 className="w-4 h-4" />
            Analytics
          </NavLink>
        </nav>
        <div className="ml-auto">
          <Link
            to="/dashboard"
            className="text-sm text-slate-400 hover:text-amber-400 flex items-center gap-1"
          >
            <LayoutDashboard className="w-4 h-4" />
            Back to dashboard
          </Link>
        </div>
      </header>
      <div className="flex-1 min-h-0">
        <Outlet />
      </div>
    </div>
  );
}
