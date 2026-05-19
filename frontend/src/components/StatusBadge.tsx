import type { ActStatus } from "../types";
import clsx from "clsx";

const config: Record<ActStatus, { label: string; classes: string }> = {
  brouillon:   { label: "Brouillon",   classes: "bg-gray-100 text-gray-700" },
  en_attente:  { label: "En attente",  classes: "bg-yellow-100 text-yellow-800" },
  signifie:    { label: "Signifié",    classes: "bg-green-100 text-green-800" },
  refuse:      { label: "Refusé",      classes: "bg-red-100 text-red-700" },
  expire:      { label: "Expiré",      classes: "bg-orange-100 text-orange-700" },
};

export default function StatusBadge({ status }: { status: ActStatus }) {
  const { label, classes } = config[status] ?? config.brouillon;
  return (
    <span className={clsx("inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold", classes)}>
      {label}
    </span>
  );
}
