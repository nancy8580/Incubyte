import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { App } from "./App.jsx";
import { AuthProvider } from "./auth/AuthContext.jsx";
import { TOKEN_STORAGE_KEY } from "./api/client.js";
import { ToastProvider } from "./components/shared/ToastProvider.jsx";

function jsonResponse(value, status = 200) {
  return new Response(JSON.stringify(value), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("regular user journey", () => {
  it("books tickets, checks the total, then cancels from booking history", async () => {
    const user = userEvent.setup();
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "member-token");
    const event = {
      id: 21,
      event_code: "JAZZ-21",
      name: "Jazz by the River",
      venue: "Riverside Hall",
      category: "concert",
      starts_at: new Date(Date.now() + 86_400_000).toISOString(),
      ticket_price: "125.50",
      seats_available: 3,
    };
    let booking = null;
    const fetchMock = vi.fn(async (url, options = {}) => {
      if (url === "/api/auth/me") return jsonResponse({ id: 7, email: "member@example.com", role: "user" });
      if (url.startsWith("/api/events/search")) return jsonResponse([event]);
      if (url === "/api/events/21/book" && options.method === "POST") {
        const request = JSON.parse(options.body);
        booking = {
          id: 90,
          user_id: 7,
          event_id: 21,
          tickets: request.tickets,
          unit_price_snapshot: "125.50",
          total_price: "251.00",
          booked_at: new Date().toISOString(),
          status: "confirmed",
          event_name: event.name,
          event_venue: event.venue,
          event_starts_at: event.starts_at,
        };
        event.seats_available -= request.tickets;
        return jsonResponse(booking, 201);
      }
      if (url === "/api/bookings/me") return jsonResponse(booking ? [booking] : []);
      if (url === "/api/bookings/90/cancel" && options.method === "POST") {
        booking = { ...booking, status: "cancelled" };
        event.seats_available += booking.tickets;
        return jsonResponse(booking);
      }
      throw new Error(`Unexpected request: ${url}`);
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <ToastProvider>
          <AuthProvider><App /></AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );

    await user.click(await screen.findByRole("button", { name: /book tickets/i }));
    await user.clear(screen.getByLabelText(/number of tickets/i));
    await user.type(screen.getByLabelText(/number of tickets/i), "2");
    expect(screen.getByText("Total: ₹251.00")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /confirm booking/i }));

    expect(await screen.findByRole("status")).toHaveTextContent("2 tickets booked for Jazz by the River.");
    expect(await screen.findByText("1 seat left")).toBeInTheDocument();

    await user.click(screen.getByRole("link", { name: /my bookings/i }));
    const cancelButton = await screen.findByRole("button", { name: /cancel booking for jazz by the river/i });
    await user.click(cancelButton);
    const dialog = screen.getByRole("dialog", { name: /cancel this booking/i });
    expect(dialog).toHaveTextContent("2 tickets for Jazz by the River");
    await user.click(within(dialog).getByRole("button", { name: /confirm cancellation/i }));

    expect(await screen.findByText("cancelled", { exact: true })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /cancel booking for jazz by the river/i })).not.toBeInTheDocument();
    expect(await screen.findByText("Booking cancelled. Your seats have been returned.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/bookings/90/cancel", expect.objectContaining({ method: "POST" }));
  });
});
