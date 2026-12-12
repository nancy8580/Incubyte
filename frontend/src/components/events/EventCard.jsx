const CATEGORY_STYLE = {
  concert: "category-coral",
  conference: "category-blue",
  sports: "category-green",
  theatre: "category-gold",
};

const CATEGORY_ART = {
  concert: "♫",
  conference: "✳",
  sports: "↗",
  theatre: "✦",
};

function formatEventDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

export function EventCard({ event, index = 0 }) {
  const category = event.category.toLowerCase();
  return (
    <article className={`event-card event-card-${index % 3}`}>
      <div className={`event-art ${CATEGORY_STYLE[category] || "category-blue"}`} aria-hidden="true">
        <span className="art-code">{event.event_code}</span>
        <span className="art-glyph">{CATEGORY_ART[category] || "✳"}</span>
        <span className="art-caption">AN OCCASION<br />TO REMEMBER</span>
      </div>
      <div className="event-card-content">
        <div className="event-meta-row">
          <span className={`category-pill ${CATEGORY_STYLE[category] || "category-blue"}`}>{event.category}</span>
          <span className="event-seats">{event.seats_available} {event.seats_available === 1 ? "seat" : "seats"} left</span>
        </div>
        <h3>{event.name}</h3>
        <p className="event-venue"><span aria-hidden="true">⌖</span>{event.venue}</p>
        <p className="event-date"><span aria-hidden="true">◷</span>{formatEventDate(event.starts_at)}</p>
        <div className="event-card-bottom">
          <span className="event-price"><strong>₹{event.ticket_price}</strong><small> / ticket</small></span>
          <span className="event-arrow" aria-hidden="true">↗</span>
        </div>
      </div>
    </article>
  );
}
