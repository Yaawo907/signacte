export type UserRole = "huissier" | "greffier" | "partie" | "admin";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  official_number: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export type ActType =
  | "commandement_payer"
  | "assignation"
  | "saisie"
  | "signification_jugement"
  | "mise_en_demeure"
  | "autre";

export type ActStatus =
  | "brouillon"
  | "en_attente"
  | "signifie"
  | "refuse"
  | "expire";

export interface BlockchainAnchor {
  tx_hash: string;
  block_number: number | null;
  block_hash: string | null;
  gas_used: number | null;
  act_hash: string;
  confirmed: string;
  network_id: number | null;
  created_at: string;
  confirmed_at: string | null;
}

export interface Document {
  id: string;
  filename_original: string;
  content_type: string;
  size_bytes: number;
  sha256_hash: string;
  is_main: boolean;
  created_at: string;
}

export interface AuditLog {
  id: string;
  action: string;
  ip_address: string | null;
  entry_hash: string;
  previous_hash: string | null;
  event_data: Record<string, unknown> | null;
  created_at: string;
}

export interface Act {
  id: string;
  reference: string;
  type: ActType;
  status: ActStatus;
  subject: string;
  description: string | null;
  huissier_id: string;
  partie_id: string;
  integrity_hash: string | null;
  signified_at: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string | null;
}

export interface ActDetail extends Act {
  huissier: User;
  partie: User;
  documents: Document[];
  blockchain_anchor: BlockchainAnchor | null;
  audit_logs: AuditLog[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}
