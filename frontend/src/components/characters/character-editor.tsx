"use client";

import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";

import { ConfirmDialog } from "@/components/common/confirm-dialog";
import type { CharacterDetail, CharacterListItem } from "@/lib/characters";
import type { StoryListItem } from "@/lib/stories";

type CustomFieldForm = {
  id: number;
  field_name: string;
  field_value: string;
  sort_order: number;
};

type CharacterEditorProps = {
  mode: "create" | "edit";
  character: CharacterDetail | null;
  characters: CharacterListItem[];
  stories: StoryListItem[];
};

type ApiError = {
  detail?: string;
};

function parseNullableNumber(value: string) {
  const trimmed = value.trim();
  if (!trimmed) {
    return null;
  }
  const parsed = Number(trimmed);
  return Number.isFinite(parsed) ? parsed : null;
}

async function parseError(response: Response) {
  const payload = (await response.json().catch(() => null)) as ApiError | null;
  return payload?.detail ?? "캐릭터 요청을 처리하지 못했습니다.";
}

function createInitialFields(character: CharacterDetail | null): CustomFieldForm[] {
  if (!character) {
    return [];
  }

  return character.custom_fields.map((field) => ({
    id: field.id,
    field_name: field.field_name,
    field_value: field.field_value,
    sort_order: field.sort_order,
  }));
}

export function CharacterEditor({ mode, character, characters, stories }: CharacterEditorProps) {
  const router = useRouter();
  const [name, setName] = useState(character?.name ?? "");
  const [age, setAge] = useState(character?.age?.toString() ?? "");
  const [gender, setGender] = useState(character?.gender ?? "");
  const [appearance, setAppearance] = useState(character?.appearance ?? "");
  const [personality, setPersonality] = useState(character?.personality ?? "");
  const [socialBackground, setSocialBackground] = useState(character?.social_background ?? "");
  const [notes, setNotes] = useState(character?.notes ?? "");
  const [commonPrompt, setCommonPrompt] = useState(character?.common_prompt ?? "");
  const [customFields, setCustomFields] = useState<CustomFieldForm[]>(createInitialFields(character));
  const [thumbnailFile, setThumbnailFile] = useState<File | null>(null);
  const [importFile, setImportFile] = useState<File | null>(null);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [message, setMessage] = useState("");
  const [isPending, startTransition] = useTransition();
  const linkedStoryCount = character ? stories.filter((story) => story.character_id === character.id).length : 0;

  function addCustomField() {
    setCustomFields((current) => [
      ...current,
      {
        id: Date.now(),
        field_name: "",
        field_value: "",
        sort_order: current.length,
      },
    ]);
  }

  function updateCustomField(index: number, patch: Partial<CustomFieldForm>) {
    setCustomFields((current) =>
      current.map((field, fieldIndex) => (fieldIndex === index ? { ...field, ...patch } : field))
    );
  }

  function removeCustomField(index: number) {
    setCustomFields((current) => current.filter((_, fieldIndex) => fieldIndex !== index));
  }

  async function uploadThumbnail(characterId: number) {
    if (!thumbnailFile) {
      return;
    }

    const formData = new FormData();
    formData.append("file", thumbnailFile);

    const response = await fetch(`/api/characters/${characterId}/thumbnail`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(await parseError(response));
    }
  }

  function handleSubmit() {
    setMessage("");

    startTransition(async () => {
      const payload = {
        name,
        age: parseNullableNumber(age),
        gender,
        appearance,
        personality,
        social_background: socialBackground,
        notes,
        common_prompt: commonPrompt,
        custom_fields: customFields
          .filter((field) => field.field_name.trim().length > 0 && field.field_value.trim().length > 0)
          .map((field, index) => ({
            field_name: field.field_name,
            field_value: field.field_value,
            sort_order: index,
          })),
      };

      const targetUrl = mode === "create" ? "/api/characters" : `/api/characters/${character?.id}`;
      const method = mode === "create" ? "POST" : "PATCH";
      const response = await fetch(targetUrl, {
        method,
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      const savedCharacter = (await response.json()) as CharacterDetail;

      try {
        await uploadThumbnail(savedCharacter.id);
      } catch (error) {
        setMessage(error instanceof Error ? error.message : "썸네일 업로드에 실패했습니다.");
        router.refresh();
        return;
      }

      setMessage(mode === "create" ? "캐릭터를 생성했습니다." : "캐릭터를 저장했습니다.");
      router.push(`/characters/${savedCharacter.id}`);
      router.refresh();
    });
  }

  function handleDeleteConfirmed() {
    if (!character) {
      return;
    }

    setMessage("");
    startTransition(async () => {
      const response = await fetch(`/api/characters/${character.id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      const payload = (await response.json()) as { message: string; deleted_story_count: number };
      setShowDeleteConfirm(false);
      setMessage(payload.message);
      const nextCharacter = characters.find((item) => item.id !== character.id);
      router.push(nextCharacter ? `/characters/${nextCharacter.id}` : "/characters/new");
      router.refresh();
    });
  }

  function handleExport() {
    if (!character) {
      return;
    }

    window.open(`/api/characters/${character.id}/export`, "_blank", "noopener,noreferrer");
  }

  function handleImport() {
    if (!importFile) {
      setMessage("가져올 JSON 파일을 선택해 주세요.");
      return;
    }

    setMessage("");
    startTransition(async () => {
      const formData = new FormData();
      formData.append("file", importFile);

      const response = await fetch("/api/characters/import", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        setMessage(await parseError(response));
        return;
      }

      const payload = (await response.json()) as { message: string; character: CharacterDetail };
      setImportFile(null);
      setMessage(payload.message);
      router.push(`/characters/${payload.character.id}`);
      router.refresh();
    });
  }

  return (
    <section className="character-editor">
      <div className="character-editor-header">
        <div>
          <p className="auth-eyebrow">{mode === "create" ? "Create Character" : "Edit Character"}</p>
          <h1>{mode === "create" ? "새 캐릭터" : character?.name ?? "캐릭터 편집"}</h1>
        </div>
        {mode === "edit" ? (
          <div className="provider-actions">
            <button className="auth-button" type="button" onClick={handleExport} disabled={isPending}>
              Export JSON
            </button>
            <button
              className="auth-button auth-button-secondary"
              type="button"
              onClick={() => setShowDeleteConfirm(true)}
              disabled={isPending}
            >
              삭제
            </button>
          </div>
        ) : null}
      </div>

      <div className="character-form-grid">
        <div className="character-main-fields">
          <label className="auth-label" htmlFor="characterName">이름</label>
          <input id="characterName" className="auth-input" value={name} onChange={(event) => setName(event.target.value)} />

          <div className="character-basic-grid">
            <div>
              <label className="auth-label" htmlFor="characterAge">나이</label>
              <input id="characterAge" className="auth-input" value={age} onChange={(event) => setAge(event.target.value)} />
            </div>
            <div>
              <label className="auth-label" htmlFor="characterGender">성별</label>
              <input id="characterGender" className="auth-input" value={gender} onChange={(event) => setGender(event.target.value)} />
            </div>
          </div>

          <label className="auth-label" htmlFor="characterAppearance">외형</label>
          <textarea id="characterAppearance" className="auth-input auth-textarea" value={appearance} onChange={(event) => setAppearance(event.target.value)} />

          <label className="auth-label" htmlFor="characterPersonality">성격</label>
          <textarea id="characterPersonality" className="auth-input auth-textarea" value={personality} onChange={(event) => setPersonality(event.target.value)} />

          <label className="auth-label" htmlFor="characterSocialBackground">사회적 관계/배경</label>
          <textarea id="characterSocialBackground" className="auth-input auth-textarea" value={socialBackground} onChange={(event) => setSocialBackground(event.target.value)} />

          <label className="auth-label" htmlFor="characterNotes">자유 메모</label>
          <textarea id="characterNotes" className="auth-input auth-textarea" value={notes} onChange={(event) => setNotes(event.target.value)} />

          <label className="auth-label" htmlFor="characterPrompt">공용 프롬프트</label>
          <textarea id="characterPrompt" className="auth-input auth-textarea" value={commonPrompt} onChange={(event) => setCommonPrompt(event.target.value)} />
        </div>

        <aside className="character-side-fields">
          <div className="auth-panel auth-panel-inner">
            <h2>썸네일</h2>
            {character?.thumbnail_path ? (
              <Image src={character.thumbnail_path} alt={character.name} width={240} height={240} className="character-thumbnail-preview" />
            ) : (
              <div className="character-thumbnail-placeholder">이미지 없음</div>
            )}
            <input
              type="file"
              accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
              className="auth-input"
              onChange={(event) => setThumbnailFile(event.target.files?.[0] ?? null)}
            />
            <p className="auth-description">허용 형식: jpg, jpeg, png, webp. 최대 5MB.</p>
          </div>

          <div className="auth-panel auth-panel-inner">
            <div className="character-custom-header">
              <h2>커스텀 필드</h2>
              <button className="auth-button" type="button" onClick={addCustomField}>
                필드 추가
              </button>
            </div>
            <div className="character-custom-list">
              {customFields.length === 0 ? (
                <p className="auth-description">아직 커스텀 필드가 없습니다.</p>
              ) : (
                customFields.map((field, index) => (
                  <div key={field.id} className="character-custom-item">
                    <input
                      className="auth-input"
                      placeholder="필드 이름"
                      value={field.field_name}
                      onChange={(event) => updateCustomField(index, { field_name: event.target.value })}
                    />
                    <textarea
                      className="auth-input auth-textarea"
                      placeholder="필드 값"
                      value={field.field_value}
                      onChange={(event) => updateCustomField(index, { field_value: event.target.value })}
                    />
                    <button className="auth-button auth-button-secondary" type="button" onClick={() => removeCustomField(index)}>
                      삭제
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="auth-panel auth-panel-inner">
            <h2>Import JSON</h2>
            <input
              type="file"
              accept=".json,application/json,text/json"
              className="auth-input"
              onChange={(event) => setImportFile(event.target.files?.[0] ?? null)}
            />
            <div className="provider-actions">
              <button className="auth-button" type="button" onClick={handleImport} disabled={isPending || !importFile}>
                가져오기
              </button>
            </div>
            <p className="auth-description">기존 ID는 무시하고 항상 새 캐릭터로 추가합니다.</p>
          </div>
        </aside>
      </div>

      <div className="provider-actions">
        <button className="auth-button" type="button" onClick={handleSubmit} disabled={isPending || name.trim().length === 0}>
          {isPending ? "저장 중..." : mode === "create" ? "캐릭터 생성" : "캐릭터 저장"}
        </button>
      </div>
      {showDeleteConfirm && character ? (
        <ConfirmDialog
          title="캐릭터를 영구 삭제할까요?"
          description={
            linkedStoryCount > 0
              ? `이 작업은 되돌릴 수 없습니다. 이 캐릭터와 함께 이 캐릭터를 사용하는 이야기 ${linkedStoryCount}개도 영구 삭제됩니다.`
              : "이 작업은 되돌릴 수 없습니다. 이 캐릭터는 영구 삭제됩니다."
          }
          confirmLabel="영구 삭제"
          isPending={isPending}
          onCancel={() => setShowDeleteConfirm(false)}
          onConfirm={handleDeleteConfirmed}
        />
      ) : null}
      {message ? <p className="auth-message">{message}</p> : null}
    </section>
  );
}
