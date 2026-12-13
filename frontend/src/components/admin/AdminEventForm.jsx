import { useState } from "react";

function dateTimeForInput(value) {
  if (!value) {
    const tomorrow = new Date(Date.now() + 86_400_000);
    tomorrow.setMinutes(tomorrow.getMinutes() - tomorrow.getTimezoneOffset());
    return tomorrow.toISOString().slice(0, 16);
  }
  const localDate = new Date(value);
  localDate.setMinutes(localDate.getMinutes() - localDate.getTimezoneOffset());
  return localDate.toISOString().slice(0, 16);
}

export function AdminEventForm({ event = null, error = "", isPending = false, onSubmit, onCancel }) {
  const [fields, setFields] = useState(() => ({
    event_code: event?.event_code || "",
    name: event?.name || "",
    venue: event?.venue || "",
    category: event?.category || "concert",
    starts_at: dateTimeForInput(event?.starts_at),
    ticket_price: event?.ticket_price || "",
    seats_available: event ? String(event.seats_available) : "",
  }));

  function changeField(name, value) {
    setFields((current) => ({ ...current, [name]: value }));
  }

  function handleSubmit(submitEvent) {
    submitEvent.preventDefault();
    onSubmit({
      event_code: fields.event_code.trim(),
      name: fields.name.trim(),
      venue: fields.venue.trim(),
      category: fields.category,
      starts_at: new Date(fields.starts_at).toISOString(),
      ticket_price: fields.ticket_price,
      seats_available: Number(fields.seats_available),
    });
  }

  return (
    <form className="admin-event-form" onSubmit={handleSubmit}>
      <div className="admin-form-heading">
        <div>
          <p className="eyebrow">EVENT DETAILS</p>
          <h2>{event ? "Edit event" : "Create an event"}</h2>
        </div>
        <button aria-label="Close event form" className="dialog-close" onClick={onCancel} type="button">×</button>
      </div>
      {error && <div className="form-alert" role="alert">{error}</div>}
      <div className="admin-form-grid">
        <div className="field"><label htmlFor="admin-event-code">Event code</label><input id="admin-event-code" maxLength="50" required value={fields.event_code} onChange={(eventChange) => changeField("event_code", eventChange.target.value)} /></div>
        <div className="field"><label htmlFor="admin-event-name">Event name</label><input id="admin-event-name" maxLength="200" required value={fields.name} onChange={(eventChange) => changeField("name", eventChange.target.value)} /></div>
        <div className="field"><label htmlFor="admin-event-venue">Venue</label><input id="admin-event-venue" maxLength="200" required value={fields.venue} onChange={(eventChange) => changeField("venue", eventChange.target.value)} /></div>
        <div className="field"><label htmlFor="admin-event-category">Category</label><select id="admin-event-category" required value={fields.category} onChange={(eventChange) => changeField("category", eventChange.target.value)}><option value="concert">Concert</option><option value="conference">Conference</option><option value="sports">Sports</option><option value="theatre">Theatre</option></select></div>
        <div className="field"><label htmlFor="admin-event-start">Starts at</label><input id="admin-event-start" required type="datetime-local" value={fields.starts_at} onChange={(eventChange) => changeField("starts_at", eventChange.target.value)} /></div>
        <div className="field"><label htmlFor="admin-event-price">Ticket price (₹)</label><input id="admin-event-price" min="0" required step="0.01" type="number" value={fields.ticket_price} onChange={(eventChange) => changeField("ticket_price", eventChange.target.value)} /></div>
        <div className="field"><label htmlFor="admin-event-seats">Seats available</label><input id="admin-event-seats" min="0" required step="1" type="number" value={fields.seats_available} onChange={(eventChange) => changeField("seats_available", eventChange.target.value)} /></div>
      </div>
      <div className="admin-form-actions">
        <button className="button button-outline" disabled={isPending} onClick={onCancel} type="button">Cancel</button>
        <button className="button button-primary" disabled={isPending} type="submit">{isPending ? "Saving…" : event ? "Save changes" : "Create event"}</button>
      </div>
    </form>
  );
}
