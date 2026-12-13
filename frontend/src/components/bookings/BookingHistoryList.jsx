function mayCancel(booking) {
  return booking.status === "confirmed"
    && booking.event_starts_at
    && new Date(booking.event_starts_at).getTime() > Date.now();
}

function formatBookedAt(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function BookingHistoryList({ bookings, onCancel }) {
  return (
    <div className="booking-history-list">
      {bookings.map((booking) => {
        const eventName = booking.event_name || `Event #${booking.event_id}`;
        const status = booking.status === "cancelled" ? "cancelled" : "confirmed";
        return (
          <article className="booking-history-card" key={booking.id}>
            <div className="booking-history-main">
              <div className="booking-status-row">
                <span className={`booking-status booking-status-${status}`}>{status}</span>
                <span className="booking-reference">BOOKING #{booking.id}</span>
              </div>
              <h2>{eventName}</h2>
              <p className="booking-event-meta">
                {booking.event_venue || "Venue details unavailable"}
                {booking.event_starts_at && <> <span aria-hidden="true">·</span> {new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(booking.event_starts_at))}</>}
              </p>
              <p className="booking-event-meta">Booked {formatBookedAt(booking.booked_at)}</p>
            </div>
            <div className="booking-history-side">
              <strong>₹{booking.total_price}</strong>
              <span>{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}</span>
              {mayCancel(booking) && (
                <button aria-label={`Cancel booking for ${eventName}`} className="text-button cancel-booking-button" onClick={() => onCancel(booking)} type="button">
                  Cancel
                </button>
              )}
            </div>
          </article>
        );
      })}
    </div>
  );
}
