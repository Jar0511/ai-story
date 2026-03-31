import Link from "next/link";

import type { ProviderCatalogEntry } from "@/lib/api-keys";
import type { CharacterListItem } from "@/lib/characters";
import type { StoryBlock, StoryDetail, StoryListItem } from "@/lib/stories";

import { StoryEditor } from "./story-editor";
import { StorySidebar } from "./story-sidebar";

type StoryWorkspaceProps = {
  mode: "create" | "edit";
  story: StoryDetail | null;
  stories: StoryListItem[];
  characters: CharacterListItem[];
  registeredProviders: ProviderCatalogEntry[];
  blocks: StoryBlock[];
};

export function StoryWorkspace({
  mode,
  story,
  stories,
  characters,
  registeredProviders,
  blocks,
}: StoryWorkspaceProps) {
  return (
    <main className="workspace-shell">
      <StorySidebar stories={stories} activeStoryId={story?.id} />
      <section className="workspace-main">
        <div className="workspace-topbar">
          <div>
            <p className="auth-eyebrow">Story Workspace</p>
            <h1>이야기 관리</h1>
          </div>
          <div className="auth-links workspace-links">
            <Link className="auth-link" href="/">
              메인
            </Link>
            <Link className="auth-link" href="/characters/new">
              캐릭터 관리
            </Link>
            <Link className="auth-link" href="/providers">
              API 키 관리
            </Link>
          </div>
        </div>
        <StoryEditor
          mode={mode}
          story={story}
          stories={stories}
          characters={characters}
          registeredProviders={registeredProviders}
          blocks={blocks}
        />
      </section>
    </main>
  );
}
