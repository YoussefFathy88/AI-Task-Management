import { apiRequest } from "@/lib/api-client";
import type { LoginRequest, RegisterRequest, TokenResponse, UserRead } from "@/types/auth";

export function registerUser(payload: RegisterRequest): Promise<UserRead> {
  return apiRequest<UserRead>("/auth/register", {
    method: "POST",
    body: payload,
  });
}

export function loginUser(payload: LoginRequest): Promise<TokenResponse> {
  return apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    body: payload,
  });
}
