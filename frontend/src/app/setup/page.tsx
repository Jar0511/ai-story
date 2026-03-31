import { redirect } from "next/navigation";

import { SetupForm } from "@/components/auth/setup-form";
import { fetchAuthState } from "@/lib/auth";

export default async function SetupPage() {
  const authState = await fetchAuthState();

  if (!authState.needs_setup) {
    redirect(authState.is_authenticated ? "/" : "/login");
  }

  return (
    <main className="auth-shell">
      <section className="auth-panel">
        <p className="auth-eyebrow">First Run Setup</p>
        <h1>최초 계정 설정</h1>
        <p className="auth-description">앱에 아직 사용자 정보가 없습니다. 닉네임과 비밀번호를 한 번만 생성해 주세요.</p>
        <SetupForm />
      </section>
    </main>
  );
}
