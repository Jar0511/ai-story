import { notFound, redirect } from "next/navigation";

import { CharacterWorkspace } from "@/components/characters/character-workspace";
import { fetchCharacter, fetchCharacters } from "@/lib/characters";
import { fetchCurrentUser } from "@/lib/auth";
import { fetchStories } from "@/lib/stories";

type CharacterPageProps = {
  params: Promise<{
    characterId: string;
  }>;
};

export default async function CharacterPage({ params }: CharacterPageProps) {
  const user = await fetchCurrentUser();
  if (!user) {
    redirect("/login");
  }

  const { characterId } = await params;
  const parsedId = Number(characterId);
  if (!Number.isFinite(parsedId)) {
    notFound();
  }

  const [characters, character, stories] = await Promise.all([
    fetchCharacters(),
    fetchCharacter(parsedId),
    fetchStories(),
  ]);

  if (!character) {
    notFound();
  }

  return <CharacterWorkspace mode="edit" character={character} characters={characters} stories={stories} />;
}
