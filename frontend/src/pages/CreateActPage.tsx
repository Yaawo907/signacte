import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Upload, X, FileText } from "lucide-react";
import Layout from "../components/Layout";
import { actsApi } from "../api/acts";
import type { ActType } from "../types";

const schema = z.object({
  type: z.enum([
    "commandement_payer", "assignation", "saisie",
    "signification_jugement", "mise_en_demeure", "autre",
  ] as const),
  subject: z.string().min(5, "Objet requis (5 caractères min.)"),
  description: z.string().optional(),
  partie_id: z.string().uuid("UUID de la partie invalide"),
});
type FormData = z.infer<typeof schema>;

const typeOptions: { value: ActType; label: string }[] = [
  { value: "commandement_payer",     label: "Commandement de payer" },
  { value: "assignation",            label: "Assignation" },
  { value: "saisie",                 label: "Saisie" },
  { value: "signification_jugement", label: "Signification de jugement" },
  { value: "mise_en_demeure",        label: "Mise en demeure" },
  { value: "autre",                  label: "Autre" },
];

export default function CreateActPage() {
  const navigate = useNavigate();
  const [files, setFiles] = useState<File[]>([]);
  const [apiError, setApiError] = useState<string | null>(null);
  const [step, setStep] = useState<"form" | "uploading" | "done">("form");

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { type: "commandement_payer" },
  });

  const onSubmit = async (data: FormData) => {
    setApiError(null);
    setStep("uploading");
    try {
      const act = await actsApi.create(data);
      // Téléversement des documents
      for (let i = 0; i < files.length; i++) {
        await actsApi.uploadDocument(act.id, files[i], i === 0);
      }
      navigate(`/acts/${act.id}`);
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

  const removeFile = (idx: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== idx));
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} o`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} Ko`;
    return `${(bytes / 1024 / 1024).toFixed(1)} Mo`;
  };

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-navy-900">Nouvel acte de signification</h1>
          <p className="text-gray-500 mt-1">Remplissez le formulaire puis téléversez vos documents</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div className="card space-y-5">
            <h2 className="font-semibold text-navy-900 border-b pb-3">Informations de l'acte</h2>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Type d'acte</label>
              <select {...register("type")} className="input-field">
                {typeOptions.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Objet</label>
              <input {...register("subject")} className="input-field" placeholder="Objet de la signification" />
              {errors.subject && <p className="text-red-500 text-xs mt-1">{errors.subject.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Description (optionnelle)</label>
              <textarea {...register("description")} className="input-field h-24 resize-none" />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Identifiant (UUID) de la partie
              </label>
              <input
                {...register("partie_id")}
                className="input-field font-mono text-sm"
                placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
              />
              {errors.partie_id && <p className="text-red-500 text-xs mt-1">{errors.partie_id.message}</p>}
              <p className="text-xs text-gray-400 mt-1">L'identifiant unique de l'utilisateur destinataire</p>
            </div>
          </div>

          {/* Documents */}
          <div className="card space-y-4">
            <h2 className="font-semibold text-navy-900 border-b pb-3">Documents</h2>
            <p className="text-sm text-gray-500">
              Les documents seront chiffrés avec AES-256-GCM dès leur téléversement.
              Formats acceptés : PDF, JPEG, PNG, Word. Taille max : 50 Mo par fichier.
            </p>

            <label className="flex flex-col items-center justify-center border-2 border-dashed border-navy-300 rounded-xl p-8 cursor-pointer hover:border-navy-500 hover:bg-navy-50 transition-colors">
              <Upload className="w-8 h-8 text-navy-400 mb-2" />
              <span className="text-sm font-medium text-navy-700">Cliquer pour ajouter des documents</span>
              <span className="text-xs text-gray-400 mt-1">PDF, JPEG, PNG, Word</span>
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
                  <li key={i} className="flex items-center gap-3 bg-gray-50 rounded-lg px-4 py-2">
                    <FileText className="w-4 h-4 text-navy-400 shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{f.name}</p>
                      <p className="text-xs text-gray-400">{formatSize(f.size)}</p>
                    </div>
                    {i === 0 && (
                      <span className="text-xs bg-navy-100 text-navy-700 px-2 py-0.5 rounded-full">Principal</span>
                    )}
                    <button type="button" onClick={() => removeFile(i)} className="text-gray-400 hover:text-red-500">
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
            <button
              type="button"
              onClick={() => navigate("/dashboard")}
              className="btn-secondary flex-1"
            >
              Annuler
            </button>
            <button
              type="submit"
              disabled={isSubmitting || step === "uploading"}
              className="btn-primary flex-1"
            >
              {step === "uploading"
                ? "Chiffrement et envoi..."
                : "Créer l'acte"}
            </button>
          </div>
        </form>
      </div>
    </Layout>
  );
}
