import { Link } from "react-router-dom";
import { Clock3, Home, Menu, Settings } from "lucide-react";

export default function ChatHeader({ onOpenSidebar, sidebarOpen }) {
  return (
    <header className="w-full min-w-0 h-14 px-4 sm:px-6 border-b border-white/10 bg-[#030712]/80 backdrop-blur-md flex items-center justify-between gap-3 z-20 shrink-0">
      <div className="flex items-center gap-3 min-w-0">
        {!sidebarOpen && (
          <button
            type="button"
            onClick={onOpenSidebar}
            className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/5 shrink-0"
            aria-label="Open sidebar"
          >
            <Menu size={18} />
          </button>
        )}

        {/* Zentora AI status header */}
        <Link to="/" className="flex items-center gap-2.5 min-w-0 group">
          <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 p-[1px] shadow-[0_0_10px_rgba(168,85,247,0.4)] shrink-0">
            <div className="w-full h-full rounded-full bg-[#090d1a] flex items-center justify-center font-bold text-[10px] text-white">
              z
            </div>
          </div>

          <div className="min-w-0">
            <div className="flex items-center gap-1.5 leading-none">
              <span className="text-xs font-semibold text-white group-hover:text-purple-300 transition-colors truncate">
                Zentora AI
              </span>
            </div>
            <div className="flex items-center gap-1 mt-0.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 shrink-0" />
              <span className="text-[10px] text-emerald-400 font-medium">Online</span>
            </div>
          </div>
        </Link>
      </div>

      {/* Consistent top navigation links */}
      <nav className="flex items-center gap-1 sm:gap-2 shrink-0">
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs text-slate-400 hover:text-white hover:bg-white/5 transition"
        >
          <Home size={14} />
          <span className="hidden sm:inline">Home</span>
        </Link>
        <Link
          to="/history"
          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs text-slate-400 hover:text-white hover:bg-white/5 transition"
        >
          <Clock3 size={14} />
          <span className="hidden sm:inline">History</span>
        </Link>
        <Link
          to="/settings"
          className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs text-slate-400 hover:text-white hover:bg-white/5 transition"
        >
          <Settings size={14} />
          <span className="hidden sm:inline">Settings</span>
        </Link>
      </nav>
    </header>
  );
}
