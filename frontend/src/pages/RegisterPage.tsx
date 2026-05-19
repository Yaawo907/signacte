import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Shield } from "lucide-react";
import { authApi } from "../api/auth";
import { useAuthStore } from "../store/authStore";
import type { UserRole } from "../types";

const schema = z.object({
  full_name: z.string().min(2, "Nom requis (2 caractères min.)"),
  email: z.string().email("Email invalide"),
  password: z.string().min(8, "8 caractères minimum"),
  role: z.enum(["huissier", "greffier", "partie", "admin"] as const),
  official_number: z.string().optional(),
});
type FormData = z.infer<typeof schema>;

const roleOptions: { value: UserRole; label: string }[] = [
  { value: "huissier",  label: "Huissier de justice" },
  { value: "greffier",  label: "Greffier" },
  { value: "partie",    label: "Partie (destinataire)" },
  { value: "admin",     label: "Administrateur" },
];

export default function RegisterPage() {
  const navigate = useNavigate();
  const { login } = useAuthStore();
  const [apiError, setApiError] = useState<string | null>(null);

  const { register, handleSubmit, watch, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { role: "partie" },
  });

  const role = watch("role");
  const needsOfficialNumber = role === "huissier" || role === "greffier";

  const onSubmit = async (data: FormData) => {
    setApiError(null);
    try {
      const resp = await authApi.register(data);
      login(resp.user, resp.access_token, resp.refresh_token);
      navigate("/dashboard");
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } };
      setApiError(err.response?.data?.detail ?? "Erreur lors de la création du compte");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <nav className="bg-navy-900 h-16 flex items-center px-6">
        <Link to="/" className="flex items-center gap-2 text-white">
          <Shield className="w-6 h-6 text-gold-400" />
          <span className="font-bold text-lg">Signacte</span>
        </Link>
      </nav>

      <div className="flex-1 flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-md">
          <div className="card">
            <div className="text-center mb-8">
              <Shield className="w-12 h-12 text-navy-900 mx-auto mb-3" />
              <h1 className="text-2xl font-bold text-navy-900">Créer un compte</h1>
              <p className="text-sm text-gray-500 mt-1">Rejoignez la plateforme Signacte</p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nom complet</label>
                <input {...register("full_name")} className="input-field" placeholder="Jean Dupont" />
                {errors.full_name && <p className="text-red-500 text-xs mt-1">{errors.full_name.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input type="email" {...register("email")} className="input-field" placeholder="vous@exemple.fr" />
                {errors.email && <p className="text-red-500 text-xs mt-1">{errors.email.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Mot de passe</label>
                <input type="password" {...register("password")} className="input-field" placeholder="8 caractères minimum" />
                {errors.password && <p className="text-red-500 text-xs mt-1">{errors.password.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Rôle</label>
                <select {...register("role")} className="input-field">
                  {roleOptions.map((o) => (
                    <option key={o.value} value={o.value}>{o.label}</option>
                  ))}
                </select>
              </div>

              {needsOfficialNumber && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Numéro officiel {role === "huissier" ? "d'huissier" : "de greffe"}
                  </label>
                  <input {...register("official_number")} className="input-field" placeholder="Ex: HJ-75-001" />
                </div>
              )}

              {apiError && (
                <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 text-sm">
                  {apiError}
                </div>
              )}

              <button type="submit" disabled={isSubmitting} className="btn-primary w-full py-2.5 mt-2">
                {isSubmitting ? "Création en cours..." : "Créer mon compte"}
              </button>
            </form>

            <p className="text-center text-sm text-gray-500 mt-6">
              Déjà inscrit ?{" "}
              <Link to="/login" className="text-navy-700 font-medium hover:underline">
                Se connecter
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
