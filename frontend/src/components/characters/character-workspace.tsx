import Link from "next/link";

import type { CharacterDetail, CharacterListItem } from "@/lib/characters";
import type { StoryListItem } from "@/lib/stories";

import { CharacterEditor } from "./character-editor";
import { CharacterSidebar } from "./character-sidebar";

type CharacterWorkspaceProps = {
  mode: "create" | "edit";
  character: CharacterDetail | null;
  characters: CharacterListItem[];
  stories: StoryListItem[];
};

export function CharacterWorkspace({ mode, character, characters, stories }: CharacterWorkspaceProps) {
  return (
    <main className="workspace-shell">
      <CharacterSidebar characters={characters} activeCharacterId={character?.id} />
      <section className="workspace-main">
        <div className="workspace-topbar">
          <div>
            <p className="auth-eyebrow">Character Workspace</p>
            <h1>캐릭터 관리</h1>
          </div>
          <div className="auth-links workspace-links">
            <Link className="auth-link" href="/">
              메인
            </Link>
            <Link className="auth-link" href="/providers">
              API 키 관리
            </Link>
            <Link className="auth-link" href="/account">
              계정 설정
            </Link>
          </div>
        </div>
        <CharacterEditor mode={mode} character={character} characters={characters} stories={stories} />
      </section>
    </main>
  );
}
