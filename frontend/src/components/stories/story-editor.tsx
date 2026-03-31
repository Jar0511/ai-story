"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState, useTransition } from "react";

import { ConfirmDialog } from "@/components/common/confirm-dialog";
import type { ProviderCatalogEntry } from "@/lib/api-keys";
import type { CharacterListItem } from "@/lib/characters";
import type { StoryBlock, StoryDetail, StoryListItem } from "@/lib/stories";

type StoryEditorProps = {
  mode: "create" | "edit";
  story: StoryDetail | null;
  stories: StoryListItem[];
  characters: CharacterListItem[];
  registeredProviders: ProviderCatalogEntry[];
  blocks: StoryBlock[];
};

type ApiError = {
  detail?: string;
};

type SuggestionMode = "opening" | "next";

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "이야기 요청을 처리하지 못했습니다.";
}

export function StoryEditor({
  mode,
  story,
  stories,
  characters,
  registeredProviders,
  blocks,
}: StoryEditorProps) {
  const router = useRouter();
  const [title, setTitle] = useState(story?.title ?? "");
  const [characterId, setCharacterId] = useState(
    story?.character_id?.toString() ?? characters[0]?.id?.toString() ?? ""
  );
  const [provider, setProvider] = useState(
    story?.model_provider ?? registeredProviders[0]?.provider ?? "openai"
  );
  const [modelName, setModelName] = useState(story?.model_name ?? "");
  const [storyPrompt, setStoryPrompt] = useState(story?.story_prompt ?? "");
  const [userContent, setUserContent] = useState("");
  const [instructionInput, setInstructionInput] = useState("");
  const [regenerateFeedback, setRegenerateFeedback] = useState("");
  const [openingKeywords, setOpeningKeywords] = useState("");
  const [nextKeywords, setNextKeywords] = useState("");
  const [openingSuggestions, setOpeningSuggestions] = useState<string[]>([]);
  const [nextSuggestions, setNextSuggestions] = useState<string[]>([]);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [message, setMessage] = useState("");
  const [isPending, startTransition] = useTransition();
  const canCreateStory = characters.length > 0 && registeredProviders.length > 0;

  const selectedProvider = useMemo(
    () => registeredProviders.find((entry) => entry.provider === provider) ?? registeredProviders[0] ?? null,
    [registeredProviders, provider]
  );

  useEffect(() => {
    if (!selectedProvider) {
      setModelName("");
      return;
    }

    const hasCurrentModel = selectedProvider.models.some((model) => model.id === modelName);
    if (!hasCurrentModel) {
      setModelName(selectedProvider.models[0]?.id ?? "");
    }
  }, [selectedProvider, modelName]);

  function handleSubmit() {
    setMessage("");

    startTransition(async () => {
      const targetUrl = mode === "create" ? "/api/stories" : `/api/stories/${story?.id}`;
      const method = mode === "create" ? "POST" : "PATCH";

      const response = await fetch(targetUrl, {
        method,
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          title,
          character_id: Number(characterId),
          model_provider: provider,
          model_name: modelName,
          story_prompt: storyPrompt,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      const savedStory = (await response.json()) as StoryDetail;
      setMessage(mode === "create" ? "이야기를 생성했습니다." : "이야기를 저장했습니다.");
      router.push(`/stories/${savedStory.id}`);
      router.refresh();
    });
  }

  function handleDeleteConfirmed() {
    if (!story) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/stories/${story.id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setShowDeleteConfirm(false);
      setMessage("이야기를 영구 삭제했습니다.");
      const nextStory = stories.find((item) => item.id !== story.id);
      router.push(nextStory ? `/stories/${nextStory.id}` : "/stories/new");
      router.refresh();
    });
  }

  function handleAddUserContent() {
    if (!story) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/stories/${story.id}/blocks`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          content: userContent,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setUserContent("");
      setMessage("본문 블록을 저장했습니다.");
      router.refresh();
    });
  }

  function handleGenerate(instruction?: string) {
    if (!story) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/stories/${story.id}/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          instruction: instruction && instruction.trim().length > 0 ? instruction : null,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setInstructionInput("");
      setMessage("AI 본문을 생성했습니다.");
      router.refresh();
    });
  }

  function handleRegenerate() {
    if (!story) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/stories/${story.id}/regenerate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          feedback: regenerateFeedback,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setRegenerateFeedback("");
      setMessage("직전 AI 본문을 재생성했습니다.");
      router.refresh();
    });
  }

  function injectSuggestion(text: string) {
    setUserContent(text);
    setMessage("추천안을 입력창에 넣었습니다.");
  }

  function sendSuggestionNow(text: string) {
    if (!story) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/stories/${story.id}/blocks`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          content: text,
        }),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      setOpeningSuggestions([]);
      setNextSuggestions([]);
      setUserContent("");
      setMessage("추천안을 바로 전송해 본문 블록으로 저장했습니다.");
      router.refresh();
    });
  }

  function requestSuggestions(mode: SuggestionMode) {
    if (!story) {
      return;
    }

    const keywords = mode === "opening" ? openingKeywords : nextKeywords;
    setMessage("");

    startTransition(async () => {
      const response = await fetch(
        `/api/stories/${story.id}/${mode === "opening" ? "suggest-opening" : "suggest-next"}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            keywords,
          }),
        }
      );

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      const payload = (await response.json()) as { suggestions: string[] };
      if (mode === "opening") {
        setOpeningSuggestions(payload.suggestions);
      } else {
        setNextSuggestions(payload.suggestions);
      }
      setMessage("추천안 3개를 불러왔습니다.");
    });
  }

  return (
    <section className="character-editor">
      <div className="character-editor-header">
        <div>
          <p className="auth-eyebrow">{mode === "create" ? "Create Story Room" : "Edit Story Room"}</p>
          <h1>{mode === "create" ? "새 이야기" : story?.title ?? "이야기 편집"}</h1>
        </div>
        {mode === "edit" ? (
          <button
            className="auth-button auth-button-secondary"
            type="button"
            onClick={() => setShowDeleteConfirm(true)}
            disabled={isPending}
          >
            삭제
          </button>
        ) : null}
      </div>

      {!canCreateStory ? (
        <section className="workspace-notice">
          <strong>이야기를 만들 준비가 아직 끝나지 않았습니다.</strong>
          <p className="auth-description">
            {characters.length === 0
              ? "먼저 캐릭터를 하나 이상 만들어 주세요."
              : "먼저 유효한 API 키를 등록해 사용할 모델을 준비해 주세요."}
          </p>
        </section>
      ) : null}

      <div className="story-form-grid">
        <div className="character-main-fields">
          <label className="auth-label" htmlFor="storyTitle">제목</label>
          <input id="storyTitle" className="auth-input" value={title} onChange={(event) => setTitle(event.target.value)} />

          <label className="auth-label" htmlFor="storyCharacter">연결 캐릭터</label>
          <select
            id="storyCharacter"
            className="auth-input"
            value={characterId}
            onChange={(event) => setCharacterId(event.target.value)}
            disabled={characters.length === 0}
          >
            {characters.map((character) => (
              <option key={character.id} value={character.id}>
                {character.name}
              </option>
            ))}
          </select>

          <label className="auth-label" htmlFor="storyProvider">모델 제공자</label>
          <select
            id="storyProvider"
            className="auth-input"
            value={provider}
            onChange={(event) => setProvider(event.target.value as typeof provider)}
            disabled={registeredProviders.length === 0}
          >
            {registeredProviders.map((entry) => (
              <option key={entry.provider} value={entry.provider}>
                {entry.display_name}
              </option>
            ))}
          </select>

          <label className="auth-label" htmlFor="storyModel">모델</label>
          <select
            id="storyModel"
            className="auth-input"
            value={modelName}
            onChange={(event) => setModelName(event.target.value)}
            disabled={!selectedProvider}
          >
            {(selectedProvider?.models ?? []).map((model) => (
              <option key={model.id} value={model.id}>
                {model.display_name}
              </option>
            ))}
          </select>

          <label className="auth-label" htmlFor="storyPrompt">이야기별 시스템 프롬프트</label>
          <textarea
            id="storyPrompt"
            className="auth-input auth-textarea"
            value={storyPrompt}
            onChange={(event) => setStoryPrompt(event.target.value)}
          />
        </div>

        <aside className="character-side-fields">
          <div className="auth-panel auth-panel-inner">
            <h2>모델 안내</h2>
            {selectedProvider ? (
              <div className="model-list">
                {selectedProvider.models.map((model) => (
                  <div key={model.id} className="story-model-card">
                    <strong>{model.display_name}</strong>
                    <span>{model.id}</span>
                    <p>{model.description}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="auth-description">등록된 유효 API 키가 없어 선택 가능한 모델이 없습니다.</p>
            )}
          </div>
        </aside>
      </div>

      <div className="provider-actions">
        <button
          className="auth-button"
          type="button"
          onClick={handleSubmit}
          disabled={
            isPending ||
            title.trim().length === 0 ||
            storyPrompt.trim().length === 0 ||
            characterId.length === 0 ||
            modelName.length === 0 ||
            !canCreateStory
          }
        >
          {isPending ? "저장 중..." : mode === "create" ? "이야기 생성" : "이야기 저장"}
        </button>
      </div>
      {showDeleteConfirm && story ? (
        <ConfirmDialog
          title="이야기를 영구 삭제할까요?"
          description="이 작업은 되돌릴 수 없습니다. 이 이야기와 세션 블록 기록이 모두 영구 삭제됩니다."
          confirmLabel="영구 삭제"
          isPending={isPending}
          onCancel={() => setShowDeleteConfirm(false)}
          onConfirm={handleDeleteConfirmed}
        />
      ) : null}
      {mode === "edit" ? (
        <section className="story-session">
          <div className="character-editor-header">
            <div>
              <p className="auth-eyebrow">Session Log</p>
              <h2>창작 세션</h2>
            </div>
          </div>

          <div className="story-log">
            {blocks.length === 0 ? (
              <p className="auth-description">아직 저장된 블록이 없습니다. 아래에서 직접 본문을 추가해 보세요.</p>
            ) : (
              blocks.map((block) => (
                <article key={block.id} className={`story-block story-block-${block.block_type}`}>
                  <header className="story-block-header">
                    <strong>
                      {block.block_type === "user_content"
                        ? "사용자 본문"
                        : block.block_type === "user_instruction"
                          ? "사용자 지시문"
                          : "AI 본문"}
                    </strong>
                    <span>#{block.order_index}</span>
                  </header>
                  <div className="story-block-content">
                    {block.content.split("\n").map((line, index) => (
                      <p key={`${block.id}-${index}`}>{line || "\u00a0"}</p>
                    ))}
                  </div>
                </article>
              ))
            )}
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>다음 본문 작성</h3>
            <textarea
              className="auth-input auth-textarea story-composer"
              value={userContent}
              onChange={(event) => setUserContent(event.target.value)}
              placeholder="다음 장면의 본문을 직접 작성하세요."
            />
            <div className="provider-actions">
              <button
                className="auth-button"
                type="button"
                onClick={handleAddUserContent}
                disabled={isPending || userContent.trim().length === 0}
              >
                본문 저장
              </button>
            </div>
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>AI 계속 생성</h3>
            <div className="provider-actions">
              <button
                className="auth-button"
                type="button"
                onClick={() => handleGenerate()}
                disabled={isPending}
              >
                {isPending ? "생성 중..." : "그냥 계속 생성"}
              </button>
            </div>
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>한 줄 지시 후 생성</h3>
            <textarea
              className="auth-input auth-textarea"
              value={instructionInput}
              onChange={(event) => setInstructionInput(event.target.value)}
              placeholder="예: 분위기를 더 서늘하게 유지해 주세요."
            />
            <div className="provider-actions">
              <button
                className="auth-button"
                type="button"
                onClick={() => handleGenerate(instructionInput)}
                disabled={isPending || instructionInput.trim().length === 0}
              >
                {isPending ? "생성 중..." : "지시문 추가 후 생성"}
              </button>
            </div>
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>직전 AI 본문 재생성</h3>
            <textarea
              className="auth-input auth-textarea"
              value={regenerateFeedback}
              onChange={(event) => setRegenerateFeedback(event.target.value)}
              placeholder="예: 묘사를 더 절제하고 감정선을 천천히 올려 주세요."
            />
            <div className="provider-actions">
              <button
                className="auth-button auth-button-secondary"
                type="button"
                onClick={handleRegenerate}
                disabled={isPending || regenerateFeedback.trim().length === 0}
              >
                {isPending ? "재생성 중..." : "피드백 후 재생성"}
              </button>
            </div>
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>시작 소재 추천</h3>
            <textarea
              className="auth-input auth-textarea"
              value={openingKeywords}
              onChange={(event) => setOpeningKeywords(event.target.value)}
              placeholder="예: 폐허 도시, 겨울 새벽, 잃어버린 서신"
            />
            <div className="provider-actions">
              <button
                className="auth-button"
                type="button"
                onClick={() => requestSuggestions("opening")}
                disabled={isPending || openingKeywords.trim().length === 0}
              >
                {isPending ? "추천 중..." : "시작 소재 추천 받기"}
              </button>
            </div>
            {openingSuggestions.length > 0 ? (
              <div className="story-suggestion-list">
                {openingSuggestions.map((suggestion, index) => (
                  <article key={`opening-${index}`} className="story-suggestion-card">
                    <p>{suggestion}</p>
                    <div className="provider-actions">
                      <button className="auth-button" type="button" onClick={() => injectSuggestion(suggestion)}>
                        입력창에 넣기
                      </button>
                      <button className="auth-button auth-button-secondary" type="button" onClick={() => sendSuggestionNow(suggestion)}>
                        바로 전송
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            ) : null}
          </div>

          <div className="auth-panel auth-panel-inner">
            <h3>다음 전개 추천</h3>
            <textarea
              className="auth-input auth-textarea"
              value={nextKeywords}
              onChange={(event) => setNextKeywords(event.target.value)}
              placeholder="예: 갈등 심화, 오해, 우연한 목격"
            />
            <div className="provider-actions">
              <button
                className="auth-button"
                type="button"
                onClick={() => requestSuggestions("next")}
                disabled={isPending || nextKeywords.trim().length === 0}
              >
                {isPending ? "추천 중..." : "다음 전개 추천 받기"}
              </button>
            </div>
            {nextSuggestions.length > 0 ? (
              <div className="story-suggestion-list">
                {nextSuggestions.map((suggestion, index) => (
                  <article key={`next-${index}`} className="story-suggestion-card">
                    <p>{suggestion}</p>
                    <div className="provider-actions">
                      <button className="auth-button" type="button" onClick={() => injectSuggestion(suggestion)}>
                        입력창에 넣기
                      </button>
                      <button className="auth-button auth-button-secondary" type="button" onClick={() => sendSuggestionNow(suggestion)}>
                        바로 전송
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            ) : null}
          </div>
        </section>
      ) : null}
      {message ? <p className="auth-message">{message}</p> : null}
    </section>
  );
}
