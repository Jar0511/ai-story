import Link from "next/link";
import { redirect } from "next/navigation";

import { ApiKeyManager } from "@/components/providers/api-key-manager";
import { fetchApiKeyEntries, fetchRegisteredProviderModels } from "@/lib/api-keys";
import { fetchCurrentUser } from "@/lib/auth";

export default async function ProvidersPage() {
  const user = await fetchCurrentUser();

  if (!user) {
    redirect("/login");
  }

  const [entries, registeredProviders] = await Promise.all([
    fetchApiKeyEntries(),
    fetchRegisteredProviderModels(),
  ]);

  return (
    <main className="auth-shell">
      <section className="auth-panel auth-panel-wide">
        <p className="auth-eyebrow">Provider Keys</p>
        <h1>AI API 키 관리</h1>
        <p className="auth-description">
          각 제공자별로 키를 한 개씩 등록할 수 있습니다. 저장 시 검증을 수행하고, DB에는 암호화된 형태로만 저장됩니다.
        </p>
        <ApiKeyManager entries={entries} registeredProviders={registeredProviders} />
        <div className="auth-links">
          <Link className="auth-link" href="/">
            메인으로 돌아가기
          </Link>
          <Link className="auth-link" href="/account">
            계정 설정으로 이동
          </Link>
        </div>
      </section>
    </main>
  );
}
