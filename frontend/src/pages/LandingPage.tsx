import { Link } from "react-router-dom";
import { Shield, Lock, Link2, FileCheck, Users, CheckCircle } from "lucide-react";

const features = [
  {
    icon: <Lock className="w-7 h-7 text-gold-500" />,
    title: "Chiffrement AES-256-GCM",
    desc: "Tous les documents sont chiffrés avec AES-256-GCM dès leur téléversement. Les clés de session sont protégées par RSA-4096.",
  },
  {
    icon: <Link2 className="w-7 h-7 text-gold-500" />,
    title: "Ancrage Blockchain",
    desc: "Chaque signification est ancrée sur la blockchain Ethereum via un smart contract immuable. La preuve d'horodatage est inaltérable.",
  },
  {
    icon: <FileCheck className="w-7 h-7 text-gold-500" />,
    title: "Traçabilité complète",
    desc: "Un journal d'audit chaîné (hash-linked) enregistre chaque action. Toute tentative de falsification est immédiatement détectable.",
  },
  {
    icon: <Users className="w-7 h-7 text-gold-500" />,
    title: "Contrôle d'accès par rôle",
    desc: "Huissiers, greffiers, parties et administrateurs disposent chacun d'un espace dédié avec des droits précisément définis.",
  },
  {
    icon: <Shield className="w-7 h-7 text-gold-500" />,
    title: "Conformité eIDAS & RGPD",
    desc: "La plateforme est conçue pour respecter le règlement européen eIDAS sur les signatures électroniques et les exigences RGPD.",
  },
  {
    icon: <CheckCircle className="w-7 h-7 text-gold-500" />,
    title: "JWT RS256 asymétrique",
    desc: "L'authentification repose sur des jetons JWT signés avec des clés RSA-4096 asymétriques pour une sécurité maximale.",
  },
];

const steps = [
  { n: "01", title: "Création de l'acte", desc: "L'huissier crée l'acte et téléverse les documents (PDF, images). Ils sont chiffrés instantanément." },
  { n: "02", title: "Hachage d'intégrité", desc: "Un hash SHA-256 est calculé sur l'ensemble acte + documents pour garantir leur intégrité." },
  { n: "03", title: "Ancrage Ethereum", desc: "Le hash est enregistré dans un smart contract Ethereum. L'horodatage est définitif et inaltérable." },
  { n: "04", title: "Notification de la partie", desc: "La partie accède à son espace sécurisé pour consulter l'acte et peut vérifier la preuve blockchain." },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Nav */}
      <nav className="bg-navy-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Shield className="w-7 h-7 text-gold-400" />
            <span className="text-xl font-bold">Signacte</span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/login" className="text-sm hover:text-gold-400 transition-colors">
              Connexion
            </Link>
            <Link
              to="/register"
              className="bg-gold-500 text-navy-900 px-4 py-2 rounded-lg text-sm font-semibold hover:bg-gold-400 transition-colors"
            >
              Créer un compte
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="bg-navy-900 text-white py-24 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 bg-navy-700 text-gold-400 px-4 py-1.5 rounded-full text-sm font-medium mb-6">
            <Shield className="w-4 h-4" />
            Blockchain · AES-256-GCM · RSA-4096
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold mb-6 leading-tight">
            La signification d'actes
            <span className="text-gold-400"> réinventée</span>
          </h1>
          <p className="text-lg sm:text-xl text-blue-200 mb-10 max-w-2xl mx-auto">
            Signacte est la plateforme de signification électronique sécurisée pour huissiers de justice.
            Chaque acte est chiffré, horodaté et ancré sur la blockchain Ethereum pour une valeur probatoire irréfutable.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/register"
              className="bg-gold-500 text-navy-900 px-8 py-3 rounded-xl font-bold text-lg hover:bg-gold-400 transition-colors"
            >
              Commencer gratuitement
            </Link>
            <Link
              to="/login"
              className="border-2 border-white text-white px-8 py-3 rounded-xl font-bold text-lg hover:bg-navy-700 transition-colors"
            >
              Se connecter
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-20 px-4 bg-gray-50">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl font-bold text-navy-900 text-center mb-3">
            Sécurité multicouche
          </h2>
          <p className="text-center text-gray-500 mb-12 max-w-xl mx-auto">
            Chaque couche de la plateforme a été conçue avec la sécurité comme priorité absolue.
          </p>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f) => (
              <div key={f.title} className="bg-white rounded-xl p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
                <div className="mb-4">{f.icon}</div>
                <h3 className="font-bold text-navy-900 mb-2">{f.title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-20 px-4">
        <div className="max-w-5xl mx-auto">
          <h2 className="text-3xl font-bold text-navy-900 text-center mb-3">
            Comment ça fonctionne ?
          </h2>
          <p className="text-center text-gray-500 mb-12">
            Un processus simple, automatisé et entièrement traçable.
          </p>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {steps.map((s) => (
              <div key={s.n} className="text-center">
                <div className="w-14 h-14 rounded-full bg-navy-900 text-gold-400 flex items-center justify-center text-xl font-extrabold mx-auto mb-4">
                  {s.n}
                </div>
                <h3 className="font-bold text-navy-900 mb-2">{s.title}</h3>
                <p className="text-sm text-gray-600">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-navy-900 text-white py-16 px-4 text-center">
        <h2 className="text-3xl font-bold mb-4">Prêt à moderniser votre étude ?</h2>
        <p className="text-blue-200 mb-8">
          Rejoignez Signacte et bénéficiez d'une signification électronique à valeur probatoire maximale.
        </p>
        <Link
          to="/register"
          className="inline-block bg-gold-500 text-navy-900 px-10 py-3 rounded-xl font-bold text-lg hover:bg-gold-400 transition-colors"
        >
          Créer mon compte
        </Link>
      </section>

      <footer className="bg-gray-900 text-gray-400 py-6 text-center text-xs">
        Signacte © {new Date().getFullYear()} — Signification électronique sécurisée · Conformité eIDAS & RGPD
      </footer>
    </div>
  );
}
