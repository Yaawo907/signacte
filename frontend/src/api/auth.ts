import { client } from "./client";
import type { TokenResponse, UserRole } from "../types";

export const authApi = {
  login: (email: string, password: string) =>
    client.post<TokenResponse>("/auth/login", { email, password }).then((r) => r.data),

  register: (data: {
    email: string;
    password: string;
    full_name: string;
    role: UserRole;
    official_number?: string;
  }) => client.post<TokenResponse>("/auth/register", data).then((r) => r.data),

  refresh: (refresh_token: string) =>
    client.post<TokenResponse>("/auth/refresh", { refresh_token }).then((r) => r.data),
};
