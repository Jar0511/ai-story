import { cookies } from "next/headers";

export type ProviderId = "openai" | "anthropic" | "google";

export type ProviderModel = {
  id: string;
  display_name: string;
  description: string;
};

export type ApiKeyEntry = {
  provider: ProviderId;
  display_name: string;
  has_key: boolean;
  is_valid: boolean;
  last_validated_at: string | null;
  models: ProviderModel[];
};

export type ProviderCatalogEntry = {
  provider: ProviderId;
  display_name: string;
  models: ProviderModel[];
};

const internalApiBaseUrl = process.env.INTERNAL_API_BASE_URL ?? "http://backend:8000";

export async function fetchApiKeyEntries(): Promise<ApiKeyEntry[]> {
  const cookieStore = await cookies();
  const response = await fetch(`${internalApiBaseUrl}/api-keys`, {
    headers: {
      Cookie: cookieStore.toString(),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch API key entries.");
  }

  return (await response.json()) as ApiKeyEntry[];
}

export async function fetchRegisteredProviderModels(): Promise<ProviderCatalogEntry[]> {
  const cookieStore = await cookies();
  const response = await fetch(`${internalApiBaseUrl}/api-keys/models`, {
    headers: {
      Cookie: cookieStore.toString(),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch registered provider models.");
  }

  const payload = (await response.json()) as { providers: ProviderCatalogEntry[] };
  return payload.providers;
}
