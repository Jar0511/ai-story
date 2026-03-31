import { cookies } from "next/headers";

export type CharacterCustomField = {
  id: number;
  field_name: string;
  field_value: string;
  sort_order: number;
};

export type CharacterListItem = {
  id: number;
  name: string;
  age: number | null;
  gender: string | null;
  thumbnail_path: string | null;
  custom_field_count: number;
  updated_at: string;
};

export type CharacterDetail = {
  id: number;
  name: string;
  age: number | null;
  gender: string | null;
  appearance: string | null;
  personality: string | null;
  social_background: string | null;
  notes: string | null;
  thumbnail_path: string | null;
  common_prompt: string | null;
  created_at: string;
  updated_at: string;
  custom_fields: CharacterCustomField[];
};

const internalApiBaseUrl = process.env.INTERNAL_API_BASE_URL ?? "http://backend:8000";

async function buildHeaders() {
  const cookieStore = await cookies();
  return {
    Cookie: cookieStore.toString(),
  };
}

export async function fetchCharacters(): Promise<CharacterListItem[]> {
  const response = await fetch(`${internalApiBaseUrl}/characters`, {
    headers: await buildHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch characters.");
  }

  return (await response.json()) as CharacterListItem[];
}

export async function fetchCharacter(characterId: number): Promise<CharacterDetail | null> {
  const response = await fetch(`${internalApiBaseUrl}/characters/${characterId}`, {
    headers: await buildHeaders(),
    cache: "no-store",
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Failed to fetch character.");
  }

  return (await response.json()) as CharacterDetail;
}
