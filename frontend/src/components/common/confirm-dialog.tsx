"use client";

type ConfirmDialogProps = {
  title: string;
  description: string;
  confirmLabel: string;
  cancelLabel?: string;
  isPending?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
};

export function ConfirmDialog({
  title,
  description,
  confirmLabel,
  cancelLabel = "취소",
  isPending = false,
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  return (
    <div className="dialog-backdrop" role="presentation">
      <div className="dialog-card" role="dialog" aria-modal="true" aria-labelledby="confirm-dialog-title">
        <p className="auth-eyebrow">Permanent Delete</p>
        <h2 id="confirm-dialog-title">{title}</h2>
        <p className="auth-description">{description}</p>
        <div className="provider-actions">
          <button className="auth-button auth-button-secondary" type="button" onClick={onCancel} disabled={isPending}>
            {cancelLabel}
          </button>
          <button className="auth-button auth-button-danger" type="button" onClick={onConfirm} disabled={isPending}>
            {isPending ? "삭제 중..." : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}
