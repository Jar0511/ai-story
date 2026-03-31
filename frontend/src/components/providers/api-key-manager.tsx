"use client";

import { useMemo, useState, useTransition } from "react";
import { useRouter } from "next/navigation";

import type { ApiKeyEntry, ProviderCatalogEntry, ProviderId } from "@/lib/api-keys";

type ApiKeyManagerProps = {
  entries: ApiKeyEntry[];
  registeredProviders: ProviderCatalogEntry[];
};

type ApiError = {
  detail?: string;
};

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "요청을 처리하지 못했습니다.";
}

export function ApiKeyManager({ entries, registeredProviders }: ApiKeyManagerProps) {
  const router = useRouter();
  const [selectedProvider, setSelectedProvider] = useState<ProviderId>(entries[0]?.provider ?? "openai");
  const [apiKey, setApiKey] = useState("");
  const [message, setMessage] = useState("");
  const [isPending, startTransition] = useTransition();

  const selectedEntry = useMemo(
    () => entries.find((entry) => entry.provider === selectedProvider) ?? entries[0],
    [entries, selectedProvider]
  );

  function handleValidate() {
    setMessage("");

    startTransition(async () => {
      const response = await fetch(`/api/api-keys/${selectedProvider}/validate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          api_key: apiKey.trim() || null,
        }),
      });

      const payload = (await response.json().catch(() => null)) as { detail?: string; is_valid?: boolean } | null;
      if (!response.ok) {
        setMessage(payload?.detail ?? "검증에 실패했습니다.");
        return;
      }

      setMessage(payload?.detail ?? "검증을 완료했습니다.");
      router.refresh();
    });
  }

  function handleSave() {
    setMessage("");

    startTransition(async () => {
      const response = await fetch(`/api/api-keys/${selectedProvider}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          api_key: apiKey,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setApiKey("");
      setMessage("API 키를 저장했습니다.");
      router.refresh();
    });
  }

  function handleDelete() {
    setMessage("");

    startTransition(async () => {
      const response = await fetch(`/api/api-keys/${selectedProvider}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setApiKey("");
      setMessage("API 키를 삭제했습니다.");
      router.refresh();
    });
  }

  return (
    <div className="auth-stack">
      <section className="auth-panel auth-panel-inner">
        <h2>제공자별 키 상태</h2>
        <div className="provider-grid">
          {entries.map((entry) => (
            <button
              key={entry.provider}
              type="button"
              className={`provider-card${selectedProvider === entry.provider ? " provider-card-active" : ""}`}
              onClick={() => setSelectedProvider(entry.provider)}
            >
              <strong>{entry.display_name}</strong>
              <span>{entry.has_key ? (entry.is_valid ? "등록 및 검증 완료" : "등록됨, 재검증 필요") : "미등록"}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="auth-panel auth-panel-inner">
        <h2>API 키 관리</h2>
        <label className="auth-label" htmlFor="provider">
          제공자
        </label>
        <select
          id="provider"
          className="auth-input"
          value={selectedProvider}
          onChange={(event) => setSelectedProvider(event.target.value as ProviderId)}
        >
          {entries.map((entry) => (
            <option key={entry.provider} value={entry.provider}>
              {entry.display_name}
            </option>
          ))}
        </select>

        <label className="auth-label" htmlFor="providerApiKey">
          API 키
        </label>
        <input
          id="providerApiKey"
          type="password"
          className="auth-input"
          value={apiKey}
          onChange={(event) => setApiKey(event.target.value)}
          placeholder={selectedEntry?.has_key ? "새 키를 입력하면 기존 키를 교체합니다." : "API 키를 입력하세요."}
        />

        <div className="provider-actions">
          <button className="auth-button" type="button" onClick={handleValidate} disabled={isPending}>
            {isPending ? "처리 중..." : "검증"}
          </button>
          <button className="auth-button" type="button" onClick={handleSave} disabled={isPending || apiKey.length < 8}>
            저장
          </button>
          <button
            className="auth-button auth-button-secondary"
            type="button"
            onClick={handleDelete}
            disabled={isPending || !selectedEntry?.has_key}
          >
            삭제
          </button>
        </div>

        {selectedEntry ? (
          <p className="auth-description">
            현재 상태: {selectedEntry.has_key ? (selectedEntry.is_valid ? "유효한 키가 등록되어 있습니다." : "키는 있지만 검증 상태가 유효하지 않습니다.") : "등록된 키가 없습니다."}
          </p>
        ) : null}
        {message ? <p className="auth-message">{message}</p> : null}
      </section>

      <section className="auth-panel auth-panel-inner">
        <h2>등록된 제공자의 사용 가능 모델</h2>
        {registeredProviders.length === 0 ? (
          <p className="auth-description">아직 유효한 API 키가 등록된 제공자가 없습니다.</p>
        ) : (
          <div className="auth-stack">
            {registeredProviders.map((provider) => (
              <div key={provider.provider}>
                <h3>{provider.display_name}</h3>
                <ul className="model-list">
                  {provider.models.map((model) => (
                    <li key={model.id}>
                      <strong>{model.display_name}</strong>
                      <span>{model.id}</span>
                      <p>{model.description}</p>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
