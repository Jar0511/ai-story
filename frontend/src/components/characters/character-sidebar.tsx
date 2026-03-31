import Link from "next/link";

import type { CharacterListItem } from "@/lib/characters";

type CharacterSidebarProps = {
  characters: CharacterListItem[];
  activeCharacterId?: number;
};

export function CharacterSidebar({ characters, activeCharacterId }: CharacterSidebarProps) {
  return (
    <aside className="character-sidebar">
      <div className="character-sidebar-header">
        <div>
          <p className="auth-eyebrow">Characters</p>
          <h2>캐릭터 목록</h2>
        </div>
        <Link className="auth-link" href="/characters/new">
          새 캐릭터
        </Link>
      </div>

      <nav className="character-nav">
        {characters.length === 0 ? (
          <p className="auth-description">아직 등록된 캐릭터가 없습니다.</p>
        ) : (
          characters.map((character) => (
            <Link
              key={character.id}
              href={`/characters/${character.id}`}
              className={`character-nav-item${activeCharacterId === character.id ? " character-nav-item-active" : ""}`}
            >
              <strong>{character.name}</strong>
              <span>
                {character.gender || "미지정"}{character.age !== null ? ` · ${character.age}세` : ""}
              </span>
            </Link>
          ))
        )}
      </nav>
    </aside>
  );
}
