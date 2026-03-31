"use client";

import { FormEvent, useState, useTransition } from "react";
import { useRouter } from "next/navigation";

type ApiError = {
  detail?: string;
};

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "초기 설정에 실패했습니다.";
}

export function SetupForm() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [isPending, startTransition] = useTransition();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    const formData = new FormData(event.currentTarget);
    const password = String(formData.get("password") ?? "");
    const confirmPassword = String(formData.get("confirmPassword") ?? "");

    if (password !== confirmPassword) {
      setMessage("비밀번호 확인이 일치하지 않습니다.");
      return;
    }

    startTransition(async () => {
      const response = await fetch("/api/auth/setup", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          nickname: formData.get("nickname"),
          password,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      router.push("/");
      router.refresh();
    });
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <label className="auth-label" htmlFor="nickname">
        닉네임
      </label>
      <input
        id="nickname"
        name="nickname"
        className="auth-input"
        minLength={2}
        maxLength={50}
        required
      />

      <label className="auth-label" htmlFor="password">
        비밀번호
      </label>
      <input
        id="password"
        name="password"
        type="password"
        className="auth-input"
        minLength={8}
        maxLength={128}
        required
      />

      <label className="auth-label" htmlFor="confirmPassword">
        비밀번호 확인
      </label>
      <input
        id="confirmPassword"
        name="confirmPassword"
        type="password"
        className="auth-input"
        minLength={8}
        maxLength={128}
        required
      />

      <button className="auth-button" type="submit" disabled={isPending}>
        {isPending ? "생성 중..." : "초기 계정 생성"}
      </button>
      {message ? <p className="auth-message">{message}</p> : null}
    </form>
  );
}
