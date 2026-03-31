import { redirect } from "next/navigation";

import { CharacterWorkspace } from "@/components/characters/character-workspace";
import { fetchCharacters } from "@/lib/characters";
import { fetchCurrentUser } from "@/lib/auth";
import { fetchStories } from "@/lib/stories";

export default async function NewCharacterPage() {
  const user = await fetchCurrentUser();
  if (!user) {
    redirect("/login");
  }

  const [characters, stories] = await Promise.all([fetchCharacters(), fetchStories()]);
  return <CharacterWorkspace mode="create" character={null} characters={characters} stories={stories} />;
}
