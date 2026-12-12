import { useAuth } from "../auth/AuthContext.jsx";
import { FilterPanel } from "../components/events/FilterPanel.jsx";
import { EventGrid } from "../components/events/EventGrid.jsx";
import { AppShell } from "../components/layout/AppShell.jsx";
import { LoadingState } from "../components/shared/LoadingState.jsx";
import { StateMessage } from "../components/shared/StateMessage.jsx";
import { useEvents } from "../hooks/useEvents.js";

export function DashboardPage() {
  const { logout } = useAuth();
  const { events, isLoading, error, search } = useEvents();

  function handleSearch(filters) {
    search(filters).catch(() => {});
  }

  return (
    <AppShell onLogout={logout}>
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
          {!isLoading && !error && events.length > 0 ? <EventGrid events={events} /> : null}
        </section>
      </main>
    </AppShell>
  );
}
