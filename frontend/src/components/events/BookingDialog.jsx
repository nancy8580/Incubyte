import { useEffect, useRef, useState } from "react";

function toMinorUnits(price) {
  const [whole, fraction = ""] = String(price).split(".");
  return BigInt(whole || "0") * 100n + BigInt((fraction + "00").slice(0, 2));
}

function fromMinorUnits(amount) {
  const whole = amount / 100n;
  const fraction = String(amount % 100n).padStart(2, "0");
  return `${whole}.${fraction}`;
}

export function BookingDialog({ event, onConfirm, onClose, isPending = false }) {
  const dialog = useRef(null);
  const [quantity, setQuantity] = useState("1");
  const [error, setError] = useState("");
  const parsedQuantity = Number(quantity);
  const quantityIsValid = Number.isInteger(parsedQuantity)
    && parsedQuantity >= 1
    && parsedQuantity <= event.seats_available;
  const total = quantityIsValid
    ? fromMinorUnits(toMinorUnits(event.ticket_price) * BigInt(parsedQuantity))
    : "—";

  useEffect(() => {
    if (typeof dialog.current?.showModal === "function") {
      dialog.current.showModal();
    } else {
      dialog.current?.setAttribute("open", "");
    }
    return () => {
      if (dialog.current?.open && typeof dialog.current.close === "function") {
        dialog.current.close();
      }
    };
  }, []);

  function handleSubmit(formEvent) {
    formEvent.preventDefault();
    if (!quantityIsValid) {
      setError(`Choose a whole number from 1 to ${event.seats_available}.`);
      return;
    }
    setError("");
    onConfirm(parsedQuantity);
  }

  return (
    <div className="dialog-scrim">
      <dialog
        aria-labelledby="booking-dialog-title"
        aria-modal="true"
        className="confirm-dialog booking-dialog"
        onCancel={(cancelEvent) => {
          cancelEvent.preventDefault();
          if (!isPending) onClose();
        }}
        ref={dialog}
      >
        <button aria-label="Close ticket picker" className="dialog-close" disabled={isPending} onClick={onClose} type="button">×</button>
        <p className="eyebrow">MAKE IT A NIGHT</p>
        <h2 id="booking-dialog-title">Book tickets</h2>
        <p className="dialog-message">{event.name} · ₹{event.ticket_price} per ticket</p>
        <form className="form-stack booking-quantity-form" noValidate onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="ticket-quantity">Number of tickets</label>
            <input
              autoFocus
              id="ticket-quantity"
              max={event.seats_available}
              min="1"
              step="1"
              type="number"
              value={quantity}
              aria-invalid={Boolean(error)}
              aria-describedby={error ? "ticket-quantity-error" : "ticket-quantity-help"}
              onChange={(inputEvent) => {
                setQuantity(inputEvent.target.value);
                setError("");
              }}
            />
            {error
              ? <p className="field-error" id="ticket-quantity-error" role="alert">{error}</p>
              : <p className="field-hint" id="ticket-quantity-help">Up to {event.seats_available} available.</p>}
          </div>
          <div className="booking-total" aria-live="polite">
            <span>Total before confirmation</span>
            <strong>Total: ₹{total}</strong>
          </div>
          <div className="dialog-actions">
            <button className="button button-outline" disabled={isPending} onClick={onClose} type="button">Back</button>
            <button className="button button-primary" disabled={isPending} type="submit">
              {isPending ? "Booking…" : "Confirm booking"}
            </button>
          </div>
        </form>
      </dialog>
    </div>
  );
}
