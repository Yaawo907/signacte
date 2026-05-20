import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Upload, X, FileText, CheckCircle2 } from "lucide-react";
import Layout from "../components/Layout";
import UserSearchInput from "../components/UserSearchInput";
import { actsApi } from "../api/acts";
import type { ActType } from "../types";

const schema = z.object({
  type: z.enum([
    "commandement_payer", "assignation", "saisie",
    "signification_jugement", "mise_en_demeure", "autre",
  ] as const),
  subject: z.string().min(5, "Objet requis (5 caractères min.)"),
  description: z.string().optional(),
  partie_id: z.string().min(1, "Veuillez sélectionner une partie"),
});
type FormData = z.infer<typeof schema>;

const typeOptions: { value: ActType; label: string; description: string }[] = [
  { value: "commandement_payer",     label: "Commandement de payer", description: "Mise en demeure de payer une dette" },
  { value: "assignation",            label: "Assignation",           description: "Convocation devant le tribunal" },
  { value: "saisie",                 label: "Saisie",                description: "Saisie de biens mobiliers ou immobiliers" },
  { value: "signification_jugement", label: "Signification de jugement", description: "Notification d'une décision de justice" },
  { value: "mise_en_demeure",        label: "Mise en demeure",       description: "Sommation formelle d'exécuter une obligation" },
  { value: "autre",                  label: "Autre",                 description: "Autre type d'acte" },
];

type Step = "form" | "documents" | "uploading" | "done";

export default function CreateActPage() {
  const navigate = useNavigate();
  const [files, setFiles] = useState<File[]>([]);
  const [apiError, setApiError] = useState<string | null>(null);
  const [step, setStep] = useState<Step>("form");
  const [createdActId, setCreatedActId] = useState<string | null>(null);

  const { register, handleSubmit, control, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { type: "commandement_payer" },
  });

  const onSubmit = async (data: FormData) => {
    setApiError(null);
    setStep("uploading");
    try {
      const act = await actsApi.create(data);
      setCreatedActId(act.id);
      for (let i = 0; i < files.length; i++) {
        await actsApi.uploadDocument(act.id, files[i], i === 0);
      }
      setStep("done");
      setTimeout(() => navigate(`/acts/${act.id}`), 1500);
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } };
      setApiError(err.response?.data?.detail ?? "Erreur lors de la création");
      setStep("form");
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = Array.from(e.target.files ?? []);
    setFiles((prev) => [...prev, ...selected]);
    e.target.value = "";
  };

  const removeFile = (idx: number) => setFiles((prev) => prev.filter((_, i) => i !== idx));

  const formatSize = (bytes: number) =>
    bytes < 1024 * 1024
      ? `${(bytes / 1024).toFixed(1)} Ko`
      : `${(bytes / 1024 / 1024).toFixed(1)} Mo`;

  if (step === "done") {
    return (
      <Layout>
        <div className="max-w-md mx-auto py-20 text-center">
          <CheckCircle2 className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-navy-900 mb-2">Acte créé avec succès</h2>
          <p className="text-gray-500">Redirection vers le détail de l'acte...</p>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-navy-900">Nouvel acte de signification</h1>
          <p className="text-gray-500 mt-1">Remplissez le formulaire puis ajoutez les documents à chiffrer</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Informations */}
          <div className="card space-y-5">
            <h2 className="font-semibold text-navy-900 border-b pb-3">Informations de l'acte</h2>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Type d'acte</label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {typeOptions.map((o) => (
                  <label key={o.value} className="relative flex cursor-pointer">
                    <input
                      type="radio"
                      value={o.value}
                      {...register("type")}
                      className="sr-only peer"
                    />
                    <div className="w-full border-2 border-gray-200 rounded-lg p-3 peer-checked:border-navy-700 peer-checked:bg-navy-50 transition-all">
                      <p className="font-medium text-sm text-navy-900">{o.label}</p>
                      <p className="text-xs text-gray-500 mt-0.5">{o.description}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Objet de l'acte</label>
              <input {...register("subject")} className="input-field" placeholder="Ex: Commandement de payer loyers impayés" />
              {errors.subject && <p className="text-red-500 text-xs mt-1">{errors.subject.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Description (optionnelle)</label>
              <textarea {...register("description")} className="input-field h-24 resize-none" placeholder="Détails supplémentaires..." />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Partie destinataire
              </label>
              <Controller
                name="partie_id"
                control={control}
                render={({ field }) => (
                  <UserSearchInput
                    value={field.value}
                    onChange={field.onChange}
                    placeholder="Rechercher par nom ou email..."
                    error={errors.partie_id?.message}
                  />
                )}
              />
              {errors.partie_id && (
                <p className="text-red-500 text-xs mt-1">{errors.partie_id.message}</p>
              )}
              <p className="text-xs text-gray-400 mt-1">Tapez au moins 2 caractères pour rechercher</p>
            </div>
          </div>

          {/* Documents */}
          <div className="card space-y-4">
            <h2 className="font-semibold text-navy-900 border-b pb-3">
              Documents
              <span className="ml-2 text-xs font-normal text-gray-500">
                (chiffrés AES-256-GCM au téléversement)
              </span>
            </h2>

            <label className="flex flex-col items-center justify-center border-2 border-dashed border-navy-300 rounded-xl p-8 cursor-pointer hover:border-navy-500 hover:bg-navy-50 transition-colors">
              <Upload className="w-8 h-8 text-navy-400 mb-2" />
              <span className="text-sm font-medium text-navy-700">Cliquer pour ajouter des documents</span>
              <span className="text-xs text-gray-400 mt-1">PDF, JPEG, PNG, Word · Max 50 Mo/fichier</span>
              <input
                type="file"
                multiple
                accept=".pdf,.jpg,.jpeg,.png,.doc,.docx"
                className="hidden"
                onChange={handleFileChange}
              />
            </label>

            {files.length > 0 && (
              <ul className="space-y-2">
                {files.map((f, i) => (
                  <li key={i} className="flex items-center gap-3 bg-gray-50 rounded-lg px-4 py-2.5">
                    <FileText className="w-4 h-4 text-navy-400 shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{f.name}</p>
                      <p className="text-xs text-gray-400">{formatSize(f.size)}</p>
                    </div>
                    {i === 0 && (
                      <span className="text-xs bg-navy-100 text-navy-700 px-2 py-0.5 rounded-full shrink-0">
                        Principal
                      </span>
                    )}
                    <button type="button" onClick={() => removeFile(i)} className="text-gray-400 hover:text-red-500 transition-colors shrink-0">
                      <X className="w-4 h-4" />
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {apiError && (
            <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 text-sm">
              {apiError}
            </div>
          )}

          <div className="flex gap-3">
            <button type="button" onClick={() => navigate("/dashboard")} className="btn-secondary flex-1">
              Annuler
            </button>
            <button type="submit" disabled={isSubmitting || step === "uploading"} className="btn-primary flex-1 py-2.5">
              {step === "uploading" ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Chiffrement en cours...
                </span>
              ) : "Créer l'acte"}
            </button>
          </div>
        </form>
      </div>
    </Layout>
  );
}
