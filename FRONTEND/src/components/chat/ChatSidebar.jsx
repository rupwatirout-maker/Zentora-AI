import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthContext } from "../../hooks/useAuth";
import { useChatContext } from "../../hooks/useChat";
import {
  Plus,
  Search,
  MessageSquare,
  Settings,
  LogOut,
  X,
  FileText,
} from "lucide-react";

export default function ChatSidebar({ onNewChat, onClose }) {
  const navigate = useNavigate();
  const { user, logout } = useAuthContext();
  const { history, historyLoading, selectHistoryItem } = useChatContext();
  const [searchQuery, setSearchQuery] = useState("");

  // Sign out and return to login screen
  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  // Filter saved conversations by user search input
  const filteredHistory = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    if (!query) {
      return history.slice(0, 20);
    }
    return history
      .filter(
        (item) =>
          (item.user_message || "").toLowerCase().includes(query) ||
          (item.ai_response || "").toLowerCase().includes(query)
      )
      .slice(0, 20);
  }, [history, searchQuery]);

  // Open a saved conversation in the main chat view
  const handleSelectConversation = (item) => {
    selectHistoryItem(item);
    onClose?.();
  };

  const displayName = user?.username || user?.full_name || "Zentora User";
  const displayEmail = user?.email || "user@zentora.ai";

  return (
    <aside className="w-64 sm:w-72 max-w-full h-full min-w-0 bg-[#030712] border-r border-white/10 flex flex-col justify-between z-40 select-none overflow-hidden">
      {/* Top Section */}
      <div className="p-4 flex-1 min-h-0 min-w-0 flex flex-col gap-4">
        {/* Brand header with Z logo */}
        <div className="flex items-center justify-between gap-2 min-w-0 shrink-0">
          <Link to="/" className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 p-[1.5px] shadow-[0_0_12px_rgba(168,85,247,0.4)] shrink-0">
              <div className="w-full h-full rounded-full bg-[#090d1a] flex items-center justify-center font-bold text-xs text-white">
                z
              </div>
            </div>
            <span className="font-semibold text-sm tracking-tight text-white truncate">
              Zentora AI
            </span>
          </Link>

          <button
            type="button"
            onClick={onClose}
            className="md:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/5"
            aria-label="Close sidebar"
          >
            <X size={18} />
          </button>
        </div>

        {/* New Chat Button */}
        <button
          type="button"
          onClick={onNewChat}
          className="w-full shrink-0 py-2.5 px-4 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 hover:border-purple-500/40 text-white font-medium text-xs flex items-center gap-2 transition duration-200 group active:scale-[0.98]"
        >
          <div className="w-5 h-5 rounded-md bg-purple-500/20 text-purple-400 flex items-center justify-center group-hover:bg-purple-500 group-hover:text-white transition">
            <Plus size={14} />
          </div>
          <span>New Chat</span>
        </button>

        {/* Search chats input */}
        <div className="relative shrink-0">
          <Search
            size={14}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
          />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search chats"
            className="w-full rounded-xl bg-[#090d1a] border border-white/5 pl-9 pr-3 py-2 text-xs text-white placeholder:text-slate-600 focus:outline-none focus:border-white/20 transition"
          />
        </div>

        {/* Recent Conversations */}
        <div className="mt-1 flex-1 min-h-0 flex flex-col gap-1 overflow-y-auto pr-1">
          <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500 px-2 mb-1 shrink-0">
            Recent
          </span>

          <div
            onClick={onNewChat}
            className="flex items-center gap-2.5 px-3 py-2 rounded-xl bg-white/[0.04] text-slate-200 text-xs font-medium cursor-pointer hover:bg-white/[0.08] transition shrink-0"
          >
            <MessageSquare size={14} className="text-purple-400 shrink-0" />
            <span className="truncate">New conversation</span>
          </div>

          <Link
            to="/history"
            className="flex items-center gap-2.5 px-3 py-2 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-white/[0.04] text-xs font-medium transition shrink-0"
          >
            <FileText size={14} className="shrink-0" />
            <span className="truncate">Conversation archives</span>
          </Link>

          {historyLoading ? (
            <p className="px-3 py-2 text-[11px] text-slate-500">
              Loading recent chats...
            </p>
          ) : filteredHistory.length === 0 ? (
            <p className="px-3 py-2 text-[11px] text-slate-600">
              {searchQuery ? "No matching chats." : "No recent chats yet."}
            </p>
          ) : (
            filteredHistory.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => handleSelectConversation(item)}
                className="w-full text-left flex items-center gap-2.5 px-3 py-2 rounded-xl text-slate-400 hover:text-white hover:bg-white/[0.05] text-xs transition shrink-0"
                title={item.user_message}
              >
                <MessageSquare size={13} className="text-slate-500 shrink-0" />
                <span className="truncate">{item.user_message}</span>
              </button>
            ))
          )}
        </div>
      </div>

      {/* Bottom Section: Settings & User Profile */}
      <div className="p-3 border-t border-white/10 flex flex-col gap-2 shrink-0">
        <Link
          to="/settings"
          className="flex items-center gap-2 px-3 py-2 rounded-xl text-xs text-slate-400 hover:text-white hover:bg-white/5 transition"
        >
          <Settings size={15} />
          <span>Settings</span>
        </Link>

        {/* User Card */}
        <div className="flex items-center justify-between p-2 rounded-xl bg-white/[0.03] border border-white/5">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-purple-600 to-indigo-600 flex items-center justify-center font-bold text-xs text-white shrink-0">
              {displayName.charAt(0).toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="text-xs font-semibold text-white truncate">
                {displayName}
              </p>
              <p className="text-[10px] text-slate-500 truncate">{displayEmail}</p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            title="Sign out"
            className="p-1.5 rounded-lg text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition"
          >
            <LogOut size={14} />
          </button>
        </div>
      </div>
    </aside>
  );
}
