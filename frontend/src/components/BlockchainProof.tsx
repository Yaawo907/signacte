import { CheckCircle2, Link2, Clock, Cpu, ShieldCheck } from "lucide-react";
import type { BlockchainAnchor } from "../types";
import { format } from "date-fns";
import { fr } from "date-fns/locale";

interface Props {
  anchor: BlockchainAnchor;
}

export default function BlockchainProof({ anchor }: Props) {
  const isConfirmed = anchor.confirmed === "confirmed" || anchor.confirmed === "simulated";
  const isSimulated = anchor.confirmed === "simulated";

  return (
    <div className="border-2 border-navy-900 rounded-xl p-5 bg-navy-50">
      <div className="flex items-center gap-2 mb-4">
        <ShieldCheck className="w-6 h-6 text-navy-900" />
        <h3 className="font-bold text-navy-900 text-lg">Preuve Blockchain</h3>
        {isSimulated && (
          <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-0.5 rounded-full font-medium">
            Mode développement
          </span>
        )}
      </div>

      <div className="space-y-3 text-sm">
        <Row
          icon={<Link2 className="w-4 h-4 text-navy-700" />}
          label="Hash de transaction"
          value={anchor.tx_hash}
          mono
        />
        <Row
          icon={<CheckCircle2 className="w-4 h-4 text-navy-700" />}
          label="Hash d'intégrité (SHA-256)"
          value={anchor.act_hash}
          mono
        />
        {anchor.block_number && (
          <Row
            icon={<Cpu className="w-4 h-4 text-navy-700" />}
            label="Bloc Ethereum"
            value={`#${anchor.block_number}`}
          />
        )}
        <Row
          icon={<Clock className="w-4 h-4 text-navy-700" />}
          label="Ancré le"
          value={format(new Date(anchor.created_at), "dd MMMM yyyy à HH:mm:ss", { locale: fr })}
        />
        {anchor.gas_used && (
          <Row
            icon={<Cpu className="w-4 h-4 text-navy-700" />}
            label="Gas consommé"
            value={anchor.gas_used.toLocaleString("fr-FR")}
          />
        )}
      </div>

      <div className={`mt-4 flex items-center gap-2 text-sm font-semibold ${isConfirmed ? "text-green-700" : "text-yellow-700"}`}>
        <CheckCircle2 className="w-4 h-4" />
        {isConfirmed
          ? isSimulated
            ? "Ancré (réseau local Ganache)"
            : "Confirmé sur la blockchain Ethereum"
          : "En attente de confirmation..."}
      </div>
    </div>
  );
}

function Row({
  icon,
  label,
  value,
  mono = false,
}: {
  icon: React.ReactNode;
  label: string;
  value: string | number;
  mono?: boolean;
}) {
  return (
    <div className="flex gap-2">
      <div className="mt-0.5 shrink-0">{icon}</div>
      <div className="min-w-0">
        <span className="text-gray-500 block">{label}</span>
        <span className={`break-all text-navy-900 ${mono ? "font-mono text-xs" : "font-medium"}`}>
          {value}
        </span>
      </div>
    </div>
  );
}
