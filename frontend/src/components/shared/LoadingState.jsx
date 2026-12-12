export function LoadingState() {
  return (
    <div className="event-grid" role="status" aria-label="Loading events">
      {Array.from({ length: 3 }, (_, index) => (
        <div className="event-skeleton" key={index} aria-hidden="true">
          <div className="skeleton-art" /><div className="skeleton-line" /><div className="skeleton-line skeleton-short" />
        </div>
      ))}
      <span className="sr-only">Finding events for you…</span>
    </div>
  );
}
