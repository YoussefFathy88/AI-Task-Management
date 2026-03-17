"use client";

import { useEffect, useMemo, useState } from "react";

import { clearStoredToken, getStoredToken, setStoredToken } from "@/lib/token-storage";

export function useAuth() {
  const [token, setToken] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setToken(getStoredToken());
    setReady(true);
  }, []);

  const api = useMemo(
    () => ({
      token,
      isAuthenticated: Boolean(token),
      ready,
      login(nextToken: string) {
        setStoredToken(nextToken);
        setToken(nextToken);
      },
      logout() {
        clearStoredToken();
        setToken(null);
      },
    }),
    [ready, token],
  );

  return api;
}
