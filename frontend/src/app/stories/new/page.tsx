import { redirect } from "next/navigation";

import { StoryWorkspace } from "@/components/stories/story-workspace";
import { fetchRegisteredProviderModels } from "@/lib/api-keys";
import { fetchCharacters } from "@/lib/characters";
import { fetchCurrentUser } from "@/lib/auth";
import { fetchStories } from "@/lib/stories";

export default async function NewStoryPage() {
  const user = await fetchCurrentUser();
  if (!user) {
    redirect("/login");
  }

  const [stories, characters, registeredProviders] = await Promise.all([
    fetchStories(),
    fetchCharacters(),
    fetchRegisteredProviderModels(),
  ]);

  return (
    <StoryWorkspace
      mode="create"
      story={null}
      stories={stories}
      characters={characters}
      registeredProviders={registeredProviders}
      blocks={[]}
    />
  );
}
