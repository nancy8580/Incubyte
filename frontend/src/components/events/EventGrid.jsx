import { EventCard } from "./EventCard.jsx";

export function EventGrid({ events, onBook }) {
  return (
    <div className="event-grid">
      {events.map((event, index) => <EventCard event={event} index={index} key={event.id} onBook={onBook} />)}
    </div>
  );
}
