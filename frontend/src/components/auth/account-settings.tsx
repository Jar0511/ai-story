"use client";

import { FormEvent, useState, useTransition } from "react";
import { useRouter } from "next/navigation";

type AccountSettingsProps = {
  nickname: string;
};

type ApiError = {
  detail?: string;
};

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "요청을 처리하지 못했습니다.";
}

export function AccountSettings({ nickname }: AccountSettingsProps) {
  const router = useRouter();
  const [nicknameValue, setNicknameValue] = useState(nickname);
  const [nicknameMessage, setNicknameMessage] = useState("");
  const [passwordMessage, setPasswordMessage] = useState("");
  const [logoutMessage, setLogoutMessage] = useState("");
  const [isNicknamePending, startNicknameTransition] = useTransition();
  const [isPasswordPending, startPasswordTransition] = useTransition();
  const [isLogoutPending, startLogoutTransition] = useTransition();

  function handleNicknameSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setNicknameMessage("");

    startNicknameTransition(async () => {
      const response = await fetch("/api/auth/nickname", {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ nickname: nicknameValue }),
      });

      if (!response.ok) {
        setNicknameMessage(await parseError(response));
        return;
      }

      setNicknameMessage("닉네임을 변경했습니다.");
      router.refresh();
    });
  }

  function handlePasswordSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPasswordMessage("");
    const form = event.currentTarget;
    const formData = new FormData(form);

    startPasswordTransition(async () => {
      const response = await fetch("/api/auth/password", {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          current_password: formData.get("currentPassword"),
          new_password: formData.get("newPassword"),
        }),
      });

      if (!response.ok) {
        setPasswordMessage(await parseError(response));
        return;
      }

      form.reset();
      setPasswordMessage("비밀번호를 변경했습니다.");
    });
  }

  function handleLogout() {
    setLogoutMessage("");

    startLogoutTransition(async () => {
      const response = await fetch("/api/auth/logout", {
        method: "POST",
      });

      if (!response.ok) {
        setLogoutMessage(await parseError(response));
        return;
      }

      router.push("/login");
      router.refresh();
    });
  }

  return (
    <div className="auth-stack">
      <section className="auth-panel">
        <h2>닉네임 변경</h2>
        <form className="auth-form" onSubmit={handleNicknameSubmit}>
          <label className="auth-label" htmlFor="nickname">
            닉네임
          </label>
          <input
            id="nickname"
            className="auth-input"
            value={nicknameValue}
            onChange={(event) => setNicknameValue(event.target.value)}
            minLength={2}
            maxLength={50}
            required
          />
          <button className="auth-button" type="submit" disabled={isNicknamePending}>
            {isNicknamePending ? "저장 중..." : "닉네임 저장"}
          </button>
          {nicknameMessage ? <p className="auth-message">{nicknameMessage}</p> : null}
        </form>
      </section>

      <section className="auth-panel">
        <h2>비밀번호 변경</h2>
        <form className="auth-form" onSubmit={handlePasswordSubmit}>
          <label className="auth-label" htmlFor="currentPassword">
            현재 비밀번호
          </label>
          <input
            id="currentPassword"
            name="currentPassword"
            type="password"
            className="auth-input"
            minLength={8}
            maxLength={128}
            required
          />

          <label className="auth-label" htmlFor="newPassword">
            새 비밀번호
          </label>
          <input
            id="newPassword"
            name="newPassword"
            type="password"
            className="auth-input"
            minLength={8}
            maxLength={128}
            required
          />

          <button className="auth-button" type="submit" disabled={isPasswordPending}>
            {isPasswordPending ? "변경 중..." : "비밀번호 변경"}
          </button>
          {passwordMessage ? <p className="auth-message">{passwordMessage}</p> : null}
        </form>
      </section>

      <section className="auth-panel">
        <h2>세션</h2>
        <p className="auth-description">이 앱은 브라우저 세션 쿠키를 사용하므로 브라우저를 닫으면 다시 로그인해야 합니다.</p>
        <button className="auth-button auth-button-secondary" type="button" onClick={handleLogout} disabled={isLogoutPending}>
          {isLogoutPending ? "로그아웃 중..." : "로그아웃"}
        </button>
        {logoutMessage ? <p className="auth-message">{logoutMessage}</p> : null}
      </section>
    </div>
  );
}
