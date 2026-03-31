import Link from "next/link";

import type { StoryListItem } from "@/lib/stories";

type StorySidebarProps = {
  stories: StoryListItem[];
  activeStoryId?: number;
};

export function StorySidebar({ stories, activeStoryId }: StorySidebarProps) {
  return (
    <aside className="story-sidebar">
      <div className="character-sidebar-header">
        <div>
          <p className="auth-eyebrow">Story Rooms</p>
          <h2>이야기 목록</h2>
        </div>
        <Link className="auth-link" href="/stories/new">
          새 이야기
        </Link>
      </div>

      <nav className="character-nav">
        {stories.length === 0 ? (
          <p className="auth-description">아직 생성된 이야기가 없습니다.</p>
        ) : (
          stories.map((story) => (
            <Link
              key={story.id}
              href={`/stories/${story.id}`}
              className={`character-nav-item${activeStoryId === story.id ? " character-nav-item-active" : ""}`}
            >
              <strong>{story.title}</strong>
              <span>{story.character_name}</span>
              <span>{story.model_provider} · {story.model_name}</span>
            </Link>
          ))
        )}
      </nav>
    </aside>
  );
}
