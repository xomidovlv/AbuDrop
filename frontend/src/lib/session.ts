// The app session token is a signed server token. It lives in sessionStorage (cleared when the tab closes).
// It is never the Telegram initData itself, and it is never sent anywhere except this API.
const KEY = "abudrop.session";

export function getToken(): string | null {
  try { return sessionStorage.getItem(KEY); } catch { return null; }
}
export function setToken(token: string | null): void {
  try {
    if (token) sessionStorage.setItem(KEY, token); else sessionStorage.removeItem(KEY);
  } catch { /* storage disabled */ }
}
