import { client } from "./client";
import type { Act, ActDetail, ActType } from "../types";

export const actsApi = {
  list: () => client.get<Act[]>("/acts/").then((r) => r.data),

  get: (id: string) => client.get<ActDetail>(`/acts/${id}`).then((r) => r.data),

  create: (data: { type: ActType; subject: string; description?: string; partie_id: string }) =>
    client.post<Act>("/acts/", data).then((r) => r.data),

  signify: (id: string) =>
    client.post<ActDetail>(`/acts/${id}/signify`).then((r) => r.data),

  getAudit: (id: string) =>
    client.get<Record<string, unknown>[]>(`/acts/${id}/audit`).then((r) => r.data),

  uploadDocument: (actId: string, file: File, isMain = false) => {
    const form = new FormData();
    form.append("act_id", actId);
    form.append("is_main", String(isMain));
    form.append("file", file);
    return client
      .post<{ id: string; filename: string; sha256_hash: string; size_bytes: number }>(
        "/documents/upload",
        form,
        { headers: { "Content-Type": "multipart/form-data" } }
      )
      .then((r) => r.data);
  },

  downloadDocument: (documentId: string) =>
    client.get(`/documents/${documentId}/download`, { responseType: "blob" }).then((r) => r.data),
};
