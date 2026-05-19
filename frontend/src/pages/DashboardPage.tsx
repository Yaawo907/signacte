import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Plus, FileText, Shield, TrendingUp } from "lucide-react";
import { format } from "date-fns";
import { fr } from "date-fns/locale";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import { actsApi } from "../api/acts";
import { useAuthStore } from "../store/authStore";
import type { Act, ActType } from "../types";

const typeLabel: Record<ActType, string> = {
  commandement_payer:     "Commandement de payer",
  assignation:            "Assignation",
  saisie:                 "Saisie",
  signification_jugement: "Signification de jugement",
  mise_en_demeure:        "Mise en demeure",
  autre:                  "Autre",
};

function StatCard({ label, value, icon }: { label: string; value: number | string; icon: React.ReactNode }) {
  return (
    <div className="card flex items-center gap-4">
      <div className="p-3 bg-navy-50 rounded-lg">{icon}</div>
      <div>
        <p className="text-2xl font-bold text-navy-900">{value}</p>
        <p className="text-sm text-gray-500">{label}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuthStore();
  const { data: acts = [], isLoading } = useQuery({
    queryKey: ["acts"],
    queryFn: actsApi.list,
  });

  const total = acts.length;
  const signifies = acts.filter((a) => a.status === "signifie").length;
  const enAttente = acts.filter((a) => a.status === "en_attente" || a.status === "brouillon").length;

  return (
    <Layout>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Tableau de bord</h1>
          <p className="text-gray-500 mt-1">Bienvenue, {user?.full_name}</p>
        </div>
        {(user?.role === "huissier" || user?.role === "admin") && (
          <Link to="/acts/new" className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            Nouvel acte
          </Link>
        )}
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <StatCard
          label="Actes total"
          value={total}
          icon={<FileText className="w-5 h-5 text-navy-700" />}
        />
        <StatCard
          label="Signifiés"
          value={signifies}
          icon={<Shield className="w-5 h-5 text-green-600" />}
        />
        <StatCard
          label="En cours"
          value={enAttente}
          icon={<TrendingUp className="w-5 h-5 text-yellow-600" />}
        />
      </div>

      {/* Liste des actes */}
      <div className="card p-0 overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2 className="font-semibold text-navy-900">Mes actes</h2>
        </div>

        {isLoading ? (
          <div className="py-16 text-center text-gray-400">Chargement...</div>
        ) : acts.length === 0 ? (
          <div className="py-16 text-center">
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">Aucun acte pour le moment</p>
            {(user?.role === "huissier" || user?.role === "admin") && (
              <Link to="/acts/new" className="mt-4 inline-block btn-primary">
                Créer un premier acte
              </Link>
            )}
          </div>
        ) : (
          <div className="divide-y divide-gray-100">
            {acts.map((act: Act) => (
              <Link
                key={act.id}
                to={`/acts/${act.id}`}
                className="flex items-center gap-4 px-6 py-4 hover:bg-gray-50 transition-colors"
              >
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-0.5">
                    <span className="font-mono text-xs text-gray-400">{act.reference}</span>
                    <StatusBadge status={act.status} />
                  </div>
                  <p className="font-medium text-navy-900 truncate">{act.subject}</p>
                  <p className="text-xs text-gray-500">{typeLabel[act.type]}</p>
                </div>
                <div className="text-right shrink-0">
                  <p className="text-xs text-gray-400">
                    {format(new Date(act.created_at), "dd MMM yyyy", { locale: fr })}
                  </p>
                  {act.signified_at && (
                    <p className="text-xs text-green-600 font-medium">
                      Signifié le {format(new Date(act.signified_at), "dd/MM/yyyy")}
                    </p>
                  )}
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}
