import { client } from "./client";
import type { User, UserRole } from "../types";

export const usersApi = {
  me: () => client.get<User>("/users/me").then((r) => r.data),

  search: (q: string, role?: UserRole) =>
    client
      .get<User[]>("/users/search", { params: { q, role } })
      .then((r) => r.data),

  list: () => client.get<User[]>("/users/").then((r) => r.data),

  deactivate: (id: string) =>
    client.patch<User>(`/users/${id}/deactivate`).then((r) => r.data),
};
