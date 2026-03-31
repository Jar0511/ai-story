import Link from "next/link";
import { redirect } from "next/navigation";

import { fetchCharacters } from "@/lib/characters";
import { fetchAuthState } from "@/lib/auth";
import { fetchStories } from "@/lib/stories";

const appName = process.env.NEXT_PUBLIC_APP_NAME ?? "AI Story";

export default async function HomePage() {
  const authState = await fetchAuthState();

  if (authState.needs_setup) {
    redirect("/setup");
  }

  if (!authState.is_authenticated) {
    redirect("/login");
  }

  const [characters, stories] = await Promise.all([fetchCharacters(), fetchStories()]);

  return (
    <main className="home-shell">
      <section className="home-hero">
        <p className="auth-eyebrow">Protected Home</p>
        <h1>{appName}</h1>
        <p className="auth-description">
          <strong>{authState.nickname}</strong> 님으로 로그인되어 있습니다. 캐릭터, 이야기, 모델 설정을 한 화면 흐름으로 이어서 관리할 수 있습니다.
        </p>
      </section>

      <section className="home-grid">
        <article className="home-card">
          <h2>현재 상태</h2>
          <p className="auth-description">등록된 캐릭터 {characters.length}명, 이야기 {stories.length}개</p>
        </article>
        <article className="home-card">
          <h2>빠른 이동</h2>
          <div className="home-links">
            <Link className="auth-link" href={characters[0] ? `/characters/${characters[0].id}` : "/characters/new"}>
              캐릭터 관리로 이동
            </Link>
            <Link className="auth-link" href={stories[0] ? `/stories/${stories[0].id}` : "/stories/new"}>
              이야기 관리로 이동
            </Link>
            <Link className="auth-link" href="/account">
              계정 설정으로 이동
            </Link>
            <Link className="auth-link" href="/providers">
              API 키 관리로 이동
            </Link>
          </div>
        </article>
      </section>
    </main>
  );
}
