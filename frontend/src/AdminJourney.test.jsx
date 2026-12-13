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

describe("administrator journey", () => {
  it("creates, edits, adds capacity, and deletes an event", async () => {
    const user = userEvent.setup();
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "admin-token");
    let events = [];
    const fetchMock = vi.fn(async (url, options = {}) => {
      if (url === "/api/auth/me") return jsonResponse({ id: 1, email: "admin@example.com", role: "admin" });
      if (url.startsWith("/api/events/search")) return jsonResponse(events);
      if (url === "/api/events" && options.method === "POST") {
        const values = JSON.parse(options.body);
        const created = { id: 41, ...values };
        events = [created];
        return jsonResponse(created, 201);
      }
      if (url === "/api/events/41" && options.method === "PUT") {
        const updated = { id: 41, ...JSON.parse(options.body) };
        events = [updated];
        return jsonResponse(updated);
      }
      if (url === "/api/events/41/add-seats" && options.method === "POST") {
        events = [{ ...events[0], seats_available: events[0].seats_available + JSON.parse(options.body).seats }];
        return jsonResponse(events[0]);
      }
      if (url === "/api/events/41" && options.method === "DELETE") {
        events = [];
        return new Response(null, { status: 204 });
      }
      throw new Error(`Unexpected request: ${url}`);
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <MemoryRouter initialEntries={["/admin/events"]}>
        <ToastProvider>
          <AuthProvider><App /></AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );

    await user.click(await screen.findByRole("button", { name: /create an event/i }));
    await user.type(screen.getByLabelText(/event code/i), "INDIE-41");
    await user.type(screen.getByLabelText(/event name/i), "Indie Night");
    await user.type(screen.getByLabelText(/^venue$/i), "Warehouse Hall");
    await user.type(screen.getByLabelText(/ticket price/i), "90.00");
    await user.type(screen.getByLabelText(/seats available/i), "20");
    await user.click(screen.getByRole("button", { name: /^create event$/i }));

    expect(await screen.findByRole("heading", { name: "Indie Night" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /edit/i }));
    const nameInput = screen.getByLabelText(/event name/i);
    await user.clear(nameInput);
    await user.type(nameInput, "Indie Night — Updated");
    await user.click(screen.getByRole("button", { name: /save changes/i }));
    expect(await screen.findByRole("heading", { name: "Indie Night — Updated" })).toBeInTheDocument();

    await user.type(screen.getByLabelText(/seats to add for indie night — updated/i), "5");
    await user.click(screen.getByRole("button", { name: /^add$/i }));
    expect(await screen.findByText("25 seats · ₹90.00 per ticket")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /delete/i }));
    const dialog = screen.getByRole("dialog", { name: /delete this event/i });
    await user.click(within(dialog).getByRole("button", { name: /delete event/i }));
    expect(await screen.findByText("Your calendar is open.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/events/41", expect.objectContaining({ method: "DELETE" }));
  });

  it("shows FastAPI validation details inside the event form", async () => {
    const user = userEvent.setup();
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "admin-token");
    const fetchMock = vi.fn(async (url, options = {}) => {
      if (url === "/api/auth/me") return jsonResponse({ id: 1, email: "admin@example.com", role: "admin" });
      if (url.startsWith("/api/events/search")) return jsonResponse([]);
      if (url === "/api/events" && options.method === "POST") {
        return jsonResponse({ detail: [{ loc: ["body", "ticket_price"], msg: "Input should be a valid decimal" }] }, 422);
      }
      throw new Error(`Unexpected request: ${url}`);
    });
    vi.stubGlobal("fetch", fetchMock);
    render(
      <MemoryRouter initialEntries={["/admin/events"]}>
        <ToastProvider><AuthProvider><App /></AuthProvider></ToastProvider>
      </MemoryRouter>,
    );

    await user.click(await screen.findByRole("button", { name: /create an event/i }));
    await user.type(screen.getByLabelText(/event code/i), "BAD-PRICE");
    await user.type(screen.getByLabelText(/event name/i), "Validation Test");
    await user.type(screen.getByLabelText(/^venue$/i), "Main Hall");
    await user.type(screen.getByLabelText(/ticket price/i), "25.00");
    await user.type(screen.getByLabelText(/seats available/i), "10");
    await user.click(screen.getByRole("button", { name: /^create event$/i }));

    expect(await screen.findByText("Input should be a valid decimal")).toHaveAttribute("role", "alert");
    expect(await screen.findByText("The event could not be saved. See the form message for details.")).toBeInTheDocument();
  });
});
