import { useParams, useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { format } from "date-fns";
import { fr } from "date-fns/locale";
import {
  FileText, Download, Send, User, Clock,
  ChevronLeft, AlertTriangle, CheckCircle2,
} from "lucide-react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import BlockchainProof from "../components/BlockchainProof";
import { actsApi } from "../api/acts";
import { useAuthStore } from "../store/authStore";
import type { ActType, AuditLog } from "../types";

const typeLabel: Record<ActType, string> = {
  commandement_payer:     "Commandement de payer",
  assignation:            "Assignation",
  saisie:                 "Saisie",
  signification_jugement: "Signification de jugement",
  mise_en_demeure:        "Mise en demeure",
  autre:                  "Autre",
};

const actionLabel: Record<string, string> = {
  ACT_CREATED:    "Acte créé",
  ACT_SIGNIFIED:  "Acte signifié",
  DOCUMENT_ADDED: "Document ajouté",
};

export default function ActDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const queryClient = useQueryClient();

  const { data: act, isLoading, error } = useQuery({
    queryKey: ["acts", id],
    queryFn: () => actsApi.get(id!),
    enabled: !!id,
  });

  const signifyMutation = useMutation({
    mutationFn: () => actsApi.signify(id!),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["acts"] }),
  });

  const handleDownload = async (docId: string, filename: string) => {
    const blob = await actsApi.downloadDocument(docId);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (isLoading) {
    return (
      <Layout>
        <div className="py-20 text-center text-gray-400">Chargement de l'acte...</div>
      </Layout>
    );
  }

  if (error || !act) {
    return (
      <Layout>
        <div className="py-20 text-center">
          <AlertTriangle className="w-10 h-10 text-red-400 mx-auto mb-3" />
          <p className="text-gray-600">Acte introuvable ou accès non autorisé.</p>
        </div>
      </Layout>
    );
  }

  const canSignify =
    (user?.role === "huissier" || user?.role === "admin") &&
    act.huissier_id === user?.id &&
    act.status !== "signifie" &&
    act.documents.length > 0;

  return (
    <Layout>
      <div className="max-w-4xl mx-auto">
        {/* Breadcrumb */}
        <button
          onClick={() => navigate("/dashboard")}
          className="flex items-center gap-1 text-sm text-gray-500 hover:text-navy-900 mb-6 transition-colors"
        >
          <ChevronLeft className="w-4 h-4" />
          Retour au tableau de bord
        </button>

        {/* Header */}
        <div className="card mb-6">
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <div>
              <div className="flex items-center gap-3 mb-1">
                <span className="font-mono text-sm text-gray-400">{act.reference}</span>
                <StatusBadge status={act.status} />
              </div>
              <h1 className="text-xl font-bold text-navy-900">{act.subject}</h1>
              <p className="text-sm text-gray-500 mt-1">{typeLabel[act.type]}</p>
            </div>

            {canSignify && (
              <button
                onClick={() => signifyMutation.mutate()}
                disabled={signifyMutation.isPending}
                className="btn-primary flex items-center gap-2"
              >
                <Send className="w-4 h-4" />
                {signifyMutation.isPending ? "Signification en cours..." : "Signifier l'acte"}
              </button>
            )}
          </div>

          {act.description && (
            <p className="mt-4 text-sm text-gray-600 border-t pt-4">{act.description}</p>
          )}

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-4 pt-4 border-t text-sm">
            <Info label="Huissier" value={act.huissier.full_name} />
            <Info label="Partie" value={act.partie.full_name} />
            <Info label="Créé le" value={format(new Date(act.created_at), "dd/MM/yyyy", { locale: fr })} />
            {act.signified_at && (
              <Info label="Signifié le" value={format(new Date(act.signified_at), "dd/MM/yyyy HH:mm", { locale: fr })} />
            )}
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          {/* Documents */}
          <div className="card">
            <h2 className="font-semibold text-navy-900 mb-4 flex items-center gap-2">
              <FileText className="w-5 h-5" />
              Documents ({act.documents.length})
            </h2>
            {act.documents.length === 0 ? (
              <p className="text-sm text-gray-400">Aucun document joint</p>
            ) : (
              <ul className="space-y-3">
                {act.documents.map((doc) => (
                  <li key={doc.id} className="flex items-center gap-3 bg-gray-50 rounded-lg p-3">
                    <FileText className="w-5 h-5 text-navy-400 shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{doc.filename_original}</p>
                      <p className="text-xs text-gray-400 font-mono">{doc.sha256_hash.slice(0, 16)}…</p>
                    </div>
                    <button
                      onClick={() => handleDownload(doc.id, doc.filename_original)}
                      className="text-navy-600 hover:text-navy-900 transition-colors"
                      title="Télécharger"
                    >
                      <Download className="w-4 h-4" />
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Blockchain */}
          {act.blockchain_anchor ? (
            <BlockchainProof anchor={act.blockchain_anchor} />
          ) : (
            <div className="card flex flex-col items-center justify-center text-center text-gray-400 py-10">
              <Clock className="w-10 h-10 mb-3" />
              <p className="text-sm">En attente d'ancrage blockchain</p>
              <p className="text-xs mt-1">Disponible après signification</p>
            </div>
          )}
        </div>

        {/* Audit trail */}
        <div className="card mt-6">
          <h2 className="font-semibold text-navy-900 mb-4 flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5" />
            Journal d'audit chaîné
          </h2>
          {act.audit_logs.length === 0 ? (
            <p className="text-sm text-gray-400">Aucune entrée d'audit</p>
          ) : (
            <div className="space-y-3">
              {act.audit_logs.map((log: AuditLog, idx) => (
                <div key={log.id} className="flex gap-3">
                  <div className="flex flex-col items-center">
                    <div className="w-7 h-7 rounded-full bg-navy-100 flex items-center justify-center text-xs font-bold text-navy-700">
                      {idx + 1}
                    </div>
                    {idx < act.audit_logs.length - 1 && <div className="w-0.5 bg-gray-200 flex-1 my-1" />}
                  </div>
                  <div className="flex-1 pb-3">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-sm text-navy-900">
                        {actionLabel[log.action] ?? log.action}
                      </span>
                      <span className="text-xs text-gray-400">
                        {format(new Date(log.created_at), "dd/MM/yyyy HH:mm:ss")}
                      </span>
                    </div>
                    <p className="font-mono text-xs text-gray-400 mt-0.5 break-all">
                      Hash : {log.entry_hash}
                    </p>
                    {log.ip_address && (
                      <p className="text-xs text-gray-400">IP : {log.ip_address}</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-gray-400">{label}</p>
      <p className="font-medium text-navy-900">{value}</p>
    </div>
  );
}
