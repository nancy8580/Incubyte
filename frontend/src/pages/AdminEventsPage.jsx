import { useState } from "react";

import { addEventSeats, createEvent, deleteEvent, updateEvent } from "../api/client.js";
import { useAuth } from "../auth/AuthContext.jsx";
import { AdminEventForm } from "../components/admin/AdminEventForm.jsx";
import { AdminEventRow } from "../components/admin/AdminEventRow.jsx";
import { AppShell } from "../components/layout/AppShell.jsx";
import { ConfirmDialog } from "../components/shared/ConfirmDialog.jsx";
import { LoadingState } from "../components/shared/LoadingState.jsx";
import { StateMessage } from "../components/shared/StateMessage.jsx";
import { useToast } from "../components/shared/ToastProvider.jsx";
import { useEvents } from "../hooks/useEvents.js";

export function AdminEventsPage() {
  const { logout, user, isAdmin } = useAuth();
  const { notify } = useToast();
  const { events, isLoading, error, search } = useEvents();
  const [showForm, setShowForm] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);
  const [formError, setFormError] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [eventToDelete, setEventToDelete] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [addingSeatsTo, setAddingSeatsTo] = useState(null);
  const [seatErrors, setSeatErrors] = useState({});

  function openCreateForm() {
    setEditingEvent(null);
    setFormError("");
    setShowForm(true);
  }

  function openEditForm(event) {
    setEditingEvent(event);
    setFormError("");
    setShowForm(true);
  }

  async function saveEvent(payload) {
    setIsSaving(true);
    setFormError("");
    try {
      if (editingEvent) {
        await updateEvent(editingEvent.id, payload);
        notify(`${editingEvent.name} has been updated.`);
      } else {
        await createEvent(payload);
        notify(`${payload.name} is on the calendar.`);
      }
      setShowForm(false);
      setEditingEvent(null);
      search({}).catch(() => {});
    } catch (saveError) {
      setFormError(saveError.message);
      notify("The event could not be saved. See the form message for details.", "error");
    } finally {
      setIsSaving(false);
    }
  }

  async function confirmDelete() {
    if (!eventToDelete) return;
    setIsDeleting(true);
    try {
      await deleteEvent(eventToDelete.id);
      notify(`${eventToDelete.name} has been deleted.`);
      setEventToDelete(null);
      search({}).catch(() => {});
    } catch (deleteError) {
      notify(deleteError.message, "error");
      setEventToDelete(null);
    } finally {
      setIsDeleting(false);
    }
  }

  async function handleAddSeats(event, seats, resetSeats) {
    setAddingSeatsTo(event.id);
    setSeatErrors((current) => ({ ...current, [event.id]: "" }));
    try {
      await addEventSeats(event.id, seats);
      resetSeats();
      notify(`${seats} ${seats === 1 ? "seat" : "seats"} added to ${event.name}.`);
      search({}).catch(() => {});
    } catch (addError) {
      setSeatErrors((current) => ({ ...current, [event.id]: addError.message }));
      notify("Seats could not be added. See the message beside the seat field.", "error");
    } finally {
      setAddingSeatsTo(null);
    }
  }

  return (
    <AppShell onLogout={logout} user={user} isAdmin={isAdmin}>
      <main className="dashboard-main secondary-page admin-page">
        <section className="secondary-hero admin-hero">
          <div>
            <p className="eyebrow">THE PEOPLE BEHIND THE PLANS</p>
            <h1>Manage events<span>.</span></h1>
            <p>Create the next occasion, keep details current, and make room for more people.</p>
          </div>
          {!showForm && <button className="button button-primary" onClick={openCreateForm} type="button">+ Create an event</button>}
        </section>

        {showForm && (
          <AdminEventForm
            key={editingEvent?.id || "new-event"}
            event={editingEvent}
            error={formError}
            isPending={isSaving}
            onCancel={() => { setShowForm(false); setEditingEvent(null); }}
            onSubmit={saveEvent}
          />
        )}

        <section className="admin-events-section" aria-labelledby="admin-events-title">
          <div className="section-heading">
            <div><p className="eyebrow">YOUR UPCOMING LINE-UP</p><h2 id="admin-events-title">Events to manage<span>.</span></h2></div>
            {!isLoading && !error && <span className="result-count">{events.length} events</span>}
          </div>
          {isLoading && <LoadingState />}
          {!isLoading && error && <StateMessage kind="error" title="Events could not be loaded." message={error} actionLabel="Try again" onAction={() => search({}).catch(() => {})} />}
          {!isLoading && !error && events.length === 0 && <StateMessage title="Your calendar is open." message="Create an upcoming event and it will appear here." actionLabel="Create an event" onAction={openCreateForm} />}
          {!isLoading && !error && events.length > 0 && (
            <div className="admin-event-list">
              {events.map((event) => (
                <AdminEventRow
                  event={event}
                  isAddingSeats={addingSeatsTo === event.id}
                  key={event.id}
                  onAddSeats={(seats, resetSeats) => handleAddSeats(event, seats, resetSeats)}
                  onDelete={setEventToDelete}
                  onEdit={openEditForm}
                  seatError={seatErrors[event.id]}
                />
              ))}
            </div>
          )}
        </section>
      </main>
      {eventToDelete && (
        <ConfirmDialog
          title="Delete this event?"
          message={`“${eventToDelete.name}” will be removed. Events with booking history cannot be deleted.`}
          confirmLabel="Delete event"
          cancelLabel="Keep event"
          isPending={isDeleting}
          onConfirm={confirmDelete}
          onClose={() => setEventToDelete(null)}
        />
      )}
    </AppShell>
  );
}
