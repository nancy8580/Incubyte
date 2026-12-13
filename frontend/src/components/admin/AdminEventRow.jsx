import { useState } from "react";

export function AdminEventRow({ event, onEdit, onDelete, onAddSeats, seatError, isAddingSeats }) {
  const [seats, setSeats] = useState("");

  function handleAddSeats(submitEvent) {
    submitEvent.preventDefault();
    onAddSeats(Number(seats), () => setSeats(""));
  }

  return (
    <article className="admin-event-row">
      <div className="admin-event-summary">
        <span className="category-pill category-blue">{event.category}</span>
        <h2>{event.name}</h2>
        <p>{event.event_code} · {event.venue}</p>
        <p>{event.seats_available} seats · ₹{event.ticket_price} per ticket</p>
      </div>
      <div className="admin-event-actions">
        <button className="button button-outline" onClick={() => onEdit(event)} type="button">Edit</button>
        <button className="button button-outline danger-outline" onClick={() => onDelete(event)} type="button">Delete</button>
        <form className="add-seats-form" onSubmit={handleAddSeats}>
          <label htmlFor={`add-seats-${event.id}`}>Add seats</label>
          <div className="add-seats-controls">
            <input
              aria-label={`Seats to add for ${event.name}`}
              id={`add-seats-${event.id}`}
              min="1"
              required
              step="1"
              type="number"
              value={seats}
              onChange={(inputEvent) => setSeats(inputEvent.target.value)}
            />
            <button className="button button-dark" disabled={isAddingSeats} type="submit">{isAddingSeats ? "Adding…" : "Add"}</button>
          </div>
          {seatError && <p className="field-error" role="alert">{seatError}</p>}
        </form>
      </div>
    </article>
  );
}
