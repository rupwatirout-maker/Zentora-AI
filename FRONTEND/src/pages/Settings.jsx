import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bell,
  Check,
  Clock3,
  Globe,
  Home,
  MessageSquare,
  Moon,
  Save,
  Sparkles,
} from "lucide-react";
import useAuth from "../hooks/useAuth";

export default function Settings() {
  const { user, token } = useAuth();

  const [settings, setSettings] = useState({
    theme: "dark",
    language: "en",
    notifications_enabled: true,
  });

  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [loading, setLoading] = useState(true);

  const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

  // Load saved workspace settings for the authenticated user
  useEffect(() => {
    const loadSettings = async () => {
      if (!user?.id || !token) {
        setLoading(false);
        return;
      }

      try {
        const response = await fetch(
          `${API_BASE_URL}/api/settings/${user.id}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        if (response.ok) {
          const data = await response.json();
          const nextSettings = {
            theme: data.theme || "dark",
            language: data.language || "en",
            notifications_enabled: data.notifications_enabled ?? true,
          };
          setSettings(nextSettings);
          document.documentElement.dataset.theme = nextSettings.theme;
        }
      } catch (err) {
        console.error("Failed to load settings:", err);
      } finally {
        setLoading(false);
      }
    };

    loadSettings();
  }, [user?.id, token, API_BASE_URL]);

  // Persist settings to backend and apply theme preference
  const saveSettings = async () => {
    if (!user?.id || !token) return;

    setSaved(false);
    setSaveError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/settings/${user.id}`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(settings),
        }
      );

      if (!response.ok) {
        const data = await response.json().catch(() => null);
        throw new Error(data?.detail || "Failed to save settings.");
      }

      document.documentElement.dataset.theme = settings.theme;
      setSaved(true);
      setTimeout(() => setSaved(false), 2500);
    } catch (err) {
      console.error("Failed to save settings:", err);
      setSaveError(err.message || "Unable to save settings.");
    }
  };

  return (
    <div className="min-h-screen w-full max-w-full overflow-x-hidden bg-[#030712] text-white flex flex-col font-sans">
      {/* Consistent Top Navigation Bar */}
      <header className="w-full min-w-0 h-14 sm:h-16 border-b border-white/10 bg-[#030712]/80 backdrop-blur-md px-4 sm:px-6 flex items-center justify-between gap-3 sticky top-0 z-30">
        <div className="flex items-center gap-3 sm:gap-4 min-w-0">
          <Link to="/" className="flex items-center gap-2 min-w-0 shrink-0 group">
            <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 p-[1px] shadow-[0_0_10px_rgba(168,85,247,0.4)] shrink-0">
              <div className="w-full h-full rounded-full bg-[#090d1a] flex items-center justify-center font-bold text-[10px] text-white">
                z
              </div>
            </div>
            <span className="text-xs sm:text-sm font-semibold text-white group-hover:text-purple-300 transition-colors truncate">
              Zentora AI
            </span>
          </Link>
          <div className="h-4 w-[1px] bg-white/10 hidden sm:block shrink-0" />
          <span className="text-xs font-semibold tracking-wider uppercase text-slate-400 hidden sm:inline truncate">
            Settings
          </span>
        </div>

        <nav className="flex items-center gap-1.5 sm:gap-2 shrink-0">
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
            to="/chat"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 text-white text-xs font-semibold hover:opacity-90 transition shadow-md shadow-purple-900/30 whitespace-nowrap"
          >
            <MessageSquare size={14} />
            <span>Workspace</span>
          </Link>
        </nav>
      </header>

      {/* Main Settings Panel */}
      <main className="flex-1 max-w-2xl w-full min-w-0 mx-auto px-4 sm:px-6 py-10 sm:py-12">
        <div className="mb-8 min-w-0">
          <div className="mb-2 flex items-center gap-2">
            <Sparkles size={14} className="text-purple-400 shrink-0" />
            <span className="text-xs font-mono uppercase tracking-widest text-slate-500">
              Workspace
            </span>
          </div>
          <h1 className="text-3xl font-bold tracking-tight text-white">
            Settings
          </h1>
          <p className="mt-1 text-xs text-slate-400">
            Manage your Zentora AI workspace preferences.
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-xs text-slate-500 bg-[#090d1a] border border-white/5 rounded-2xl animate-pulse">
            Loading settings...
          </div>
        ) : (
          <div className="space-y-6 min-w-0">
            {/* Appearance Section */}
            <div className="border-b border-white/10 pb-6">
              <div className="flex items-center gap-3 mb-3 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-white/5 flex items-center justify-center text-slate-300 shrink-0">
                  <Moon size={16} />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-white">Appearance</p>
                  <p className="text-xs text-slate-400">
                    Choose your workspace theme.
                  </p>
                </div>
              </div>

              <select
                value={settings.theme}
                onChange={(e) =>
                  setSettings((prev) => ({ ...prev, theme: e.target.value }))
                }
                className="w-full rounded-xl bg-[#090d1a] border border-white/10 px-4 py-2.5 text-xs text-white focus:outline-none focus:border-purple-500 transition"
              >
                <option value="dark">Dark</option>
                <option value="light">Light</option>
              </select>
            </div>

            {/* Language Section */}
            <div className="border-b border-white/10 pb-6 flex items-center justify-between gap-4 min-w-0">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-white/5 flex items-center justify-center text-slate-300 shrink-0">
                  <Globe size={16} />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-white">Language</p>
                  <p className="text-xs text-slate-400">
                    Select your workspace language.
                  </p>
                </div>
              </div>

              <select
                value={settings.language}
                onChange={(e) =>
                  setSettings((prev) => ({ ...prev, language: e.target.value }))
                }
                className="rounded-xl bg-[#090d1a] border border-white/10 px-3 py-2 text-xs text-white focus:outline-none focus:border-purple-500 transition shrink-0"
              >
                <option value="en">English</option>
              </select>
            </div>

            {/* Notifications Section */}
            <div className="border-b border-white/10 pb-6 flex items-center justify-between gap-4 min-w-0">
              <div className="flex items-center gap-3 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-white/5 flex items-center justify-center text-slate-300 shrink-0">
                  <Bell size={16} />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-white">Notifications</p>
                  <p className="text-xs text-slate-400">
                    Allow workspace notifications.
                  </p>
                </div>
              </div>

              <button
                type="button"
                aria-label="Toggle notifications"
                onClick={() =>
                  setSettings((prev) => ({
                    ...prev,
                    notifications_enabled: !prev.notifications_enabled,
                  }))
                }
                className={`relative h-6 w-11 rounded-full transition-colors shrink-0 ${
                  settings.notifications_enabled ? "bg-[#a855f7]" : "bg-white/10"
                }`}
              >
                <span
                  className={`absolute top-1 h-4 w-4 rounded-full bg-white transition-transform ${
                    settings.notifications_enabled ? "left-6" : "left-1"
                  }`}
                />
              </button>
            </div>

            {saveError && (
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-xs text-red-300">
                {saveError}
              </div>
            )}

            {/* Save Button */}
            <div className="flex items-center justify-end gap-3 pt-2">
              {saved && (
                <span className="text-xs text-emerald-400 flex items-center gap-1 font-medium">
                  <Check size={14} /> Saved
                </span>
              )}

              <button
                type="button"
                onClick={saveSettings}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-xs font-semibold text-white transition active:scale-95 shadow-md"
              >
                <Save size={14} />
                <span>Save changes</span>
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
