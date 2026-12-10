import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { fetchMe, getAuthConfig, hasSession, loginDev, loginWithTelegram, logout, type AuthConfig, type MeOut } from "../api/account";
import { ApiError } from "../api/client";

interface AuthState {
  status: "loading" | "anonymous" | "authed" | "error";
  me: MeOut | null;
  config: AuthConfig | null;
  error: string | null;
  refresh: () => Promise<void>;
  signOut: () => void;
  devLogin: () => Promise<void>;
}

const Ctx = createContext<AuthState | null>(null);

function telegramInitData(): string | null {
  const data = (window as any)?.Telegram?.WebApp?.initData;
  return typeof data === "string" && data.length > 0 ? data : null;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthState["status"]>("loading");
  const [me, setMe] = useState<MeOut | null>(null);
  const [config, setConfig] = useState<AuthConfig | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = async () => {
    try {
      if (!hasSession()) {
        const initData = telegramInitData();
        if (initData) await loginWithTelegram(initData);
      }
      if (!hasSession()) { setStatus("anonymous"); setMe(null); return; }
      setMe(await fetchMe());
      setStatus("authed");
      setError(null);
    } catch (e) {
      setMe(null);
      setError(e instanceof ApiError ? e.message : "Noma'lum xatolik");
      setStatus(e instanceof ApiError && e.status === 401 ? "anonymous" : "error");
    }
  };

  useEffect(() => {
    getAuthConfig().then(setConfig).catch(() => setConfig({ telegram_auth: false, dev_mock_auth: false }));
    refresh();
  }, []);

  const signOut = () => { logout(); setMe(null); setStatus("anonymous"); };

  const devLogin = async () => {
    setError(null);
    try {
      await loginDev(900000001, "dev_user");
      await refresh();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Dev kirish amalga oshmadi");
    }
  };

  return (
    <Ctx.Provider value={{ status, me, config, error, refresh, signOut, devLogin }}>
      {children}
    </Ctx.Provider>
  );
}

export function useAuth(): AuthState {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAuth must be used inside AuthProvider");
  return v;
}
