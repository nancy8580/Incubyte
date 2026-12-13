import { useRef, useState } from "react";

import { bookEvent } from "../api/client.js";
import { useAuth } from "../auth/AuthContext.jsx";
import { BookingDialog } from "../components/events/BookingDialog.jsx";
import { FilterPanel } from "../components/events/FilterPanel.jsx";
import { EventGrid } from "../components/events/EventGrid.jsx";
import { AppShell } from "../components/layout/AppShell.jsx";
import { LoadingState } from "../components/shared/LoadingState.jsx";
import { StateMessage } from "../components/shared/StateMessage.jsx";
import { useToast } from "../components/shared/ToastProvider.jsx";
import { useEvents } from "../hooks/useEvents.js";

export function DashboardPage() {
  const { logout, user, isAdmin } = useAuth();
  const { notify } = useToast();
  const { events, isLoading, error, search } = useEvents();
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [isBooking, setIsBooking] = useState(false);
  const activeFilters = useRef({});

  function handleSearch(filters) {
    activeFilters.current = filters;
    search(filters).catch(() => {});
  }

  async function handleBooking(tickets) {
    setIsBooking(true);
    try {
      await bookEvent(selectedEvent.id, tickets);
      notify(`${tickets} ${tickets === 1 ? "ticket" : "tickets"} booked for ${selectedEvent.name}.`);
      setSelectedEvent(null);
      search(activeFilters.current).catch(() => {});
    } catch (bookingError) {
      notify(bookingError.message, "error");
    } finally {
      setIsBooking(false);
    }
  }

  return (
    <AppShell onLogout={logout} user={user} isAdmin={isAdmin}>
      <main className="dashboard-main">
        <section className="dashboard-hero">
          <div className="hero-copy">
            <p className="eyebrow">LESS SCROLLING. MORE STORIES.</p>
            <h1>Make room for<br /><span className="text-coral italic">a good night.</span></h1>
            <p className="hero-description">The best plans are the ones you haven’t made yet. Find your next live moment.</p>
          </div>
          <div className="hero-orbit" aria-hidden="true">
            <span className="orbit orbit-one" /><span className="orbit orbit-two" />
            <span className="orbit-spark spark-one">✳</span><span className="orbit-spark spark-two">✦</span>
            <span className="orbit-label">GO<br />OUT<br /><b>MORE</b></span>
          </div>
        </section>

        <FilterPanel onSearch={handleSearch} isSearching={isLoading} />

        <section className="events-section" aria-labelledby="events-heading">
          <div className="section-heading">
            <div>
              <p className="eyebrow">GOOD THINGS AHEAD</p>
              <h2 id="events-heading">Coming up near you<span>.</span></h2>
            </div>
            {!isLoading && !error && <span className="result-count">{events.length} {events.length === 1 ? "event" : "events"}</span>}
          </div>
          {isLoading ? <LoadingState /> : null}
          {!isLoading && error ? (
            <StateMessage
              kind="error"
              title="We couldn’t load the line-up."
              message={error}
              actionLabel="Try again"
              onAction={() => search({}).catch(() => {})}
            />
          ) : null}
          {!isLoading && !error && events.length === 0 ? (
            <StateMessage
              title="No events match just yet."
              message="Try widening your filters or check back soon. Your next great night is out there."
              actionLabel="Show all upcoming events"
              onAction={() => search({}).catch(() => {})}
            />
          ) : null}
          {!isLoading && !error && events.length > 0 ? <EventGrid events={events} onBook={setSelectedEvent} /> : null}
        </section>
      </main>
      {selectedEvent && (
        <BookingDialog
          event={selectedEvent}
          isPending={isBooking}
          onConfirm={handleBooking}
          onClose={() => setSelectedEvent(null)}
        />
      )}
    </AppShell>
  );
}
