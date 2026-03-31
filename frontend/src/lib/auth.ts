import { cookies } from "next/headers";

export type AuthState = {
  needs_setup: boolean;
  is_authenticated: boolean;
  nickname: string | null;
};

export type CurrentUser = {
  id: number;
  nickname: string;
  created_at: string;
  updated_at: string;
};

const internalApiBaseUrl = process.env.INTERNAL_API_BASE_URL ?? "http://backend:8000";

export async function fetchAuthState(): Promise<AuthState> {
  const cookieStore = await cookies();
  const response = await fetch(`${internalApiBaseUrl}/auth/state`, {
    headers: {
      Cookie: cookieStore.toString(),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch auth state.");
  }

  return (await response.json()) as AuthState;
}

export async function fetchCurrentUser(): Promise<CurrentUser | null> {
  const cookieStore = await cookies();
  const response = await fetch(`${internalApiBaseUrl}/auth/me`, {
    headers: {
      Cookie: cookieStore.toString(),
    },
    cache: "no-store",
  });

  if (response.status === 401) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Failed to fetch current user.");
  }

  return (await response.json()) as CurrentUser;
}
