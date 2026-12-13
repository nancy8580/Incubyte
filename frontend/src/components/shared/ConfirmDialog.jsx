import { useEffect, useRef } from "react";

export function ConfirmDialog({
  title,
  message,
  confirmLabel = "Confirm",
  cancelLabel = "Go back",
  isPending = false,
  onConfirm,
  onClose,
}) {
  const dialog = useRef(null);
  const cancelButton = useRef(null);

  useEffect(() => {
    if (typeof dialog.current?.showModal === "function") {
      dialog.current.showModal();
    } else {
      dialog.current?.setAttribute("open", "");
    }
    cancelButton.current?.focus();
    return () => {
      if (dialog.current?.open && typeof dialog.current.close === "function") {
        dialog.current.close();
      }
    };
  }, []);

  function handleCancel(event) {
    event.preventDefault();
    if (!isPending) onClose();
  }

  return (
    <div className="dialog-scrim">
      <dialog
        aria-labelledby="confirm-dialog-title"
        aria-modal="true"
        className="confirm-dialog"
        onCancel={handleCancel}
        ref={dialog}
      >
        <p className="eyebrow">PLEASE CONFIRM</p>
        <h2 id="confirm-dialog-title">{title}</h2>
        <p className="dialog-message">{message}</p>
        <div className="dialog-actions">
          <button className="button button-outline" disabled={isPending} onClick={onClose} ref={cancelButton} type="button">
            {cancelLabel}
          </button>
          <button className="button button-danger" disabled={isPending} onClick={onConfirm} type="button">
            {isPending ? "Please wait…" : confirmLabel}
          </button>
        </div>
      </dialog>
    </div>
  );
}
