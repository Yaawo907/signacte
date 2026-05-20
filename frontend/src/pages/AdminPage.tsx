import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { format } from "date-fns";
import { fr } from "date-fns/locale";
import { Users, ShieldOff, CheckCircle2, Search } from "lucide-react";
import Layout from "../components/Layout";
import { usersApi } from "../api/users";
import { useAuthStore } from "../store/authStore";
import { useNavigate } from "react-router-dom";
import type { User, UserRole } from "../types";

const roleLabel: Record<UserRole, string> = {
  huissier: "Huissier",
  greffier: "Greffier",
  partie:   "Partie",
  admin:    "Admin",
};

const roleBadge: Record<UserRole, string> = {
  huissier: "bg-blue-100 text-blue-800",
  greffier: "bg-purple-100 text-purple-800",
  partie:   "bg-gray-100 text-gray-700",
  admin:    "bg-red-100 text-red-700",
};

export default function AdminPage() {
  const { user } = useAuthStore();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");

  if (user?.role !== "admin") {
    navigate("/dashboard");
    return null;
  }

  const { data: users = [], isLoading } = useQuery({
    queryKey: ["admin-users"],
    queryFn: usersApi.list,
  });

  const deactivateMutation = useMutation({
    mutationFn: (id: string) => usersApi.deactivate(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });

  const filtered = users.filter(
    (u: User) =>
      u.full_name.toLowerCase().includes(search.toLowerCase()) ||
      u.email.toLowerCase().includes(search.toLowerCase())
  );

  const stats = {
    total: users.length,
    huissiers: users.filter((u: User) => u.role === "huissier").length,
    actifs: users.filter((u: User) => u.is_active).length,
  };

  return (
    <Layout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-navy-900 flex items-center gap-2">
          <Users className="w-6 h-6" />
          Administration des utilisateurs
        </h1>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        {[
          { label: "Utilisateurs total", value: stats.total },
          { label: "Huissiers", value: stats.huissiers },
          { label: "Comptes actifs", value: stats.actifs },
        ].map((s) => (
          <div key={s.label} className="card text-center">
            <p className="text-3xl font-bold text-navy-900">{s.value}</p>
            <p className="text-sm text-gray-500">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Recherche */}
      <div className="card p-0 overflow-hidden">
        <div className="px-6 py-4 border-b flex items-center gap-3">
          <Search className="w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filtrer par nom ou email..."
            className="flex-1 outline-none text-sm"
          />
        </div>

        {isLoading ? (
          <div className="py-12 text-center text-gray-400">Chargement...</div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Utilisateur</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Rôle</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Statut</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Inscription</th>
                <th className="text-left px-6 py-3 font-medium text-gray-600">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {filtered.map((u: User) => (
                <tr key={u.id} className="hover:bg-gray-50">
                  <td className="px-6 py-3">
                    <p className="font-medium text-navy-900">{u.full_name}</p>
                    <p className="text-xs text-gray-500">{u.email}</p>
                    {u.official_number && (
                      <p className="text-xs text-gray-400 font-mono">{u.official_number}</p>
                    )}
                  </td>
                  <td className="px-6 py-3">
                    <span className={`inline-flex px-2 py-0.5 rounded-full text-xs font-semibold ${roleBadge[u.role]}`}>
                      {roleLabel[u.role]}
                    </span>
                  </td>
                  <td className="px-6 py-3">
                    <span className={`inline-flex items-center gap-1 text-xs font-semibold ${u.is_active ? "text-green-700" : "text-red-600"}`}>
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      {u.is_active ? "Actif" : "Désactivé"}
                    </span>
                  </td>
                  <td className="px-6 py-3 text-gray-500">
                    {format(new Date(u.created_at), "dd MMM yyyy", { locale: fr })}
                  </td>
                  <td className="px-6 py-3">
                    {u.is_active && u.role !== "admin" && (
                      <button
                        onClick={() => deactivateMutation.mutate(u.id)}
                        disabled={deactivateMutation.isPending}
                        className="flex items-center gap-1 text-xs text-red-600 hover:text-red-800 font-medium transition-colors"
                      >
                        <ShieldOff className="w-3.5 h-3.5" />
                        Désactiver
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </Layout>
  );
}
