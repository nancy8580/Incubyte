import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { cancelBooking, listMyBookings } from "../api/client.js";
import { BookingHistoryList } from "../components/bookings/BookingHistoryList.jsx";
import { AppShell } from "../components/layout/AppShell.jsx";
import { ConfirmDialog } from "../components/shared/ConfirmDialog.jsx";
import { StateMessage } from "../components/shared/StateMessage.jsx";
import { useAuth } from "../auth/AuthContext.jsx";
import { useToast } from "../components/shared/ToastProvider.jsx";

export function MyBookingsPage() {
  const { logout, user, isAdmin } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const [bookings, setBookings] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedBooking, setSelectedBooking] = useState(null);
  const [isCancelling, setIsCancelling] = useState(false);

  const loadBookings = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      setBookings(await listMyBookings());
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadBookings();
  }, [loadBookings]);

  async function confirmCancellation() {
    if (!selectedBooking) return;
    setIsCancelling(true);
    try {
      const updated = await cancelBooking(selectedBooking.id);
      setBookings((current) => current.map((booking) => booking.id === updated.id ? updated : booking));
      setSelectedBooking(null);
      notify("Booking cancelled. Your seats have been returned.");
    } catch (cancelError) {
      notify(cancelError.message, "error");
    } finally {
      setIsCancelling(false);
    }
  }

  return (
    <AppShell onLogout={logout} user={user} isAdmin={isAdmin}>
      <main className="dashboard-main secondary-page">
        <section className="secondary-hero">
          <p className="eyebrow">YOUR PLANS, ALL IN ONE PLACE</p>
          <h1>My bookings<span>.</span></h1>
          <p>Every good night you’ve got coming up.</p>
        </section>
        {isLoading && <div className="route-loading" role="status">Loading your bookings…</div>}
        {!isLoading && error && (
          <StateMessage kind="error" title="We couldn’t load your bookings." message={error} actionLabel="Try again" onAction={loadBookings} />
        )}
        {!isLoading && !error && bookings.length === 0 && (
          <StateMessage title="Nothing on the calendar yet." message="When you book an event, it will show up here." actionLabel="Explore events" onAction={() => navigate("/dashboard")} />
        )}
        {!isLoading && !error && bookings.length > 0 && (
          <BookingHistoryList bookings={bookings} onCancel={setSelectedBooking} />
        )}
      </main>
      {selectedBooking && (
        <ConfirmDialog
          title="Cancel this booking?"
          message={`${selectedBooking.tickets} ${selectedBooking.tickets === 1 ? "ticket" : "tickets"} for ${selectedBooking.event_name} will be cancelled and the seats returned.`}
          confirmLabel="Confirm cancellation"
          cancelLabel="Keep booking"
          isPending={isCancelling}
          onConfirm={confirmCancellation}
          onClose={() => setSelectedBooking(null)}
        />
      )}
    </AppShell>
  );
}
