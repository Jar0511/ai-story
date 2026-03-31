import { redirect } from "next/navigation";

import { LoginForm } from "@/components/auth/login-form";
import { fetchAuthState } from "@/lib/auth";

export default async function LoginPage() {
  const authState = await fetchAuthState();

  if (authState.needs_setup) {
    redirect("/setup");
  }

  if (authState.is_authenticated) {
    redirect("/");
  }

  return (
    <main className="auth-shell">
      <section className="auth-panel">
        <p className="auth-eyebrow">Single User Login</p>
        <h1>로그인</h1>
        <p className="auth-description">최초 설정 이후에는 비밀번호만 입력하면 됩니다.</p>
        <LoginForm />
      </section>
    </main>
  );
}
