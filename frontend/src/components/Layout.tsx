import { Link, useNavigate } from "react-router-dom";
import { Shield, LogOut, LayoutDashboard, Plus, Settings } from "lucide-react";
import { useAuthStore } from "../store/authStore";

const roleLabel: Record<string, string> = {
  huissier: "Huissier",
  greffier: "Greffier",
  partie: "Partie",
  admin: "Administrateur",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-navy-900 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Link to="/dashboard" className="flex items-center gap-2">
              <Shield className="w-7 h-7 text-gold-400" />
              <span className="text-xl font-bold tracking-tight">Signacte</span>
            </Link>

            <nav className="hidden md:flex items-center gap-6">
              <Link to="/dashboard" className="flex items-center gap-1.5 text-sm hover:text-gold-400 transition-colors">
                <LayoutDashboard className="w-4 h-4" />
                Tableau de bord
              </Link>
              {(user?.role === "huissier" || user?.role === "admin") && (
                <Link to="/acts/new" className="flex items-center gap-1.5 text-sm hover:text-gold-400 transition-colors">
                  <Plus className="w-4 h-4" />
                  Nouvel acte
                </Link>
              )}
              {user?.role === "admin" && (
                <Link to="/admin" className="flex items-center gap-1.5 text-sm hover:text-gold-400 transition-colors">
                  <Settings className="w-4 h-4" />
                  Administration
                </Link>
              )}
            </nav>

            <div className="flex items-center gap-4">
              <div className="text-right hidden sm:block">
                <p className="text-sm font-medium">{user?.full_name}</p>
                <p className="text-xs text-blue-200">{roleLabel[user?.role ?? ""]}</p>
              </div>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1.5 text-sm hover:text-gold-400 transition-colors"
              >
                <LogOut className="w-4 h-4" />
                <span className="hidden sm:inline">Déconnexion</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-navy-900 text-blue-200 py-4 text-center text-xs">
        <p>Signacte © {new Date().getFullYear()} — Signification électronique sécurisée · Ancré sur Blockchain Ethereum</p>
      </footer>
    </div>
  );
}
