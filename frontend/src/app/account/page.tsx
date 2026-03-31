import Link from "next/link";
import { redirect } from "next/navigation";

import { AccountSettings } from "@/components/auth/account-settings";
import { fetchCurrentUser } from "@/lib/auth";

export default async function AccountPage() {
  const user = await fetchCurrentUser();

  if (!user) {
    redirect("/login");
  }

  return (
    <main className="auth-shell">
      <section className="auth-panel auth-panel-wide">
        <p className="auth-eyebrow">Account Settings</p>
        <h1>계정 설정</h1>
        <p className="auth-description">
          현재 로그인 계정은 <strong>{user.nickname}</strong> 입니다.
        </p>
        <AccountSettings nickname={user.nickname} />
        <div className="auth-links">
          <Link className="auth-link" href="/characters/new">
            캐릭터 관리로 이동
          </Link>
          <Link className="auth-link" href="/stories/new">
            이야기 관리로 이동
          </Link>
          <Link className="auth-link" href="/providers">
            API 키 관리로 이동
          </Link>
          <Link className="auth-link" href="/">
            메인으로 돌아가기
          </Link>
        </div>
      </section>
    </main>
  );
}
