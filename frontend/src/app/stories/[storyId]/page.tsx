import { notFound, redirect } from "next/navigation";

import { StoryWorkspace } from "@/components/stories/story-workspace";
import { fetchRegisteredProviderModels } from "@/lib/api-keys";
import { fetchCharacters } from "@/lib/characters";
import { fetchCurrentUser } from "@/lib/auth";
import { fetchStories, fetchStory, fetchStoryBlocks } from "@/lib/stories";

type StoryPageProps = {
  params: Promise<{
    storyId: string;
  }>;
};

export default async function StoryPage({ params }: StoryPageProps) {
  const user = await fetchCurrentUser();
  if (!user) {
    redirect("/login");
  }

  const { storyId } = await params;
  const parsedId = Number(storyId);
  if (!Number.isFinite(parsedId)) {
    notFound();
  }

  const [stories, story, characters, registeredProviders, blocks] = await Promise.all([
    fetchStories(),
    fetchStory(parsedId),
    fetchCharacters(),
    fetchRegisteredProviderModels(),
    fetchStoryBlocks(parsedId),
  ]);

  if (!story) {
    notFound();
  }

  return (
    <StoryWorkspace
      mode="edit"
      story={story}
      stories={stories}
      characters={characters}
      registeredProviders={registeredProviders}
      blocks={blocks}
    />
  );
}
