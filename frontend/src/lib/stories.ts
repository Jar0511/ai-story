import { cookies } from "next/headers";

import type { ProviderId } from "@/lib/api-keys";
export type StoryBlockType = "user_content" | "user_instruction" | "ai_content";

export type StoryListItem = {
  id: number;
  title: string;
  character_id: number;
  character_name: string;
  model_provider: ProviderId;
  model_name: string;
  updated_at: string;
};

export type StoryDetail = {
  id: number;
  title: string;
  character_id: number;
  character_name: string;
  model_provider: ProviderId;
  model_name: string;
  story_prompt: string;
  created_at: string;
  updated_at: string;
};

export type StoryBlock = {
  id: number;
  story_id: number;
  block_type: StoryBlockType;
  content: string;
  order_index: number;
  created_at: string;
  updated_at: string;
};

const internalApiBaseUrl = process.env.INTERNAL_API_BASE_URL ?? "http://backend:8000";

async function buildHeaders() {
  const cookieStore = await cookies();
  return {
    Cookie: cookieStore.toString(),
  };
}

export async function fetchStories(): Promise<StoryListItem[]> {
  const response = await fetch(`${internalApiBaseUrl}/stories`, {
    headers: await buildHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch stories.");
  }

  return (await response.json()) as StoryListItem[];
}

export async function fetchStory(storyId: number): Promise<StoryDetail | null> {
  const response = await fetch(`${internalApiBaseUrl}/stories/${storyId}`, {
    headers: await buildHeaders(),
    cache: "no-store",
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    throw new Error("Failed to fetch story.");
  }

  return (await response.json()) as StoryDetail;
}

export async function fetchStoryBlocks(storyId: number): Promise<StoryBlock[]> {
  const response = await fetch(`${internalApiBaseUrl}/stories/${storyId}/blocks`, {
    headers: await buildHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Failed to fetch story blocks.");
  }

  return (await response.json()) as StoryBlock[];
}
