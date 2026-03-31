"use client";

import { FormEvent, useState, useTransition } from "react";
import { useRouter } from "next/navigation";

type ApiError = {
  detail?: string;
};

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "로그인에 실패했습니다.";
}

export function LoginForm() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [isPending, startTransition] = useTransition();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    const formData = new FormData(event.currentTarget);

    startTransition(async () => {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          password: formData.get("password"),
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

      <button className="auth-button" type="submit" disabled={isPending}>
        {isPending ? "로그인 중..." : "로그인"}
      </button>
      {message ? <p className="auth-message">{message}</p> : null}
    </form>
  );
}
