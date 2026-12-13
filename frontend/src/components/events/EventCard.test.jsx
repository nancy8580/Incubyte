import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { EventCard } from "./EventCard.jsx";

function makeEvent(overrides = {}) {
  return {
    id: 1,
    event_code: "JAZZ-101",
    name: "Jazz by the River",
    venue: "Riverside Hall",
    category: "concert",
    starts_at: new Date(Date.now() + 86_400_000).toISOString(),
    ticket_price: "125.50",
    seats_available: 8,
    ...overrides,
  };
}

describe("EventCard booking action", () => {
  it.each([
    ["sold out", makeEvent({ seats_available: 0 }), /sold out/i],
    ["already started", makeEvent({ starts_at: "2020-01-01T00:00:00Z" }), /already started/i],
  ])("disables booking and explains when the event is %s", (_case, event, reason) => {
    render(<EventCard event={event} onBook={vi.fn()} />);

    const bookButton = screen.getByRole("button", { name: /book tickets/i });
    expect(bookButton).toBeDisabled();
    expect(bookButton).toHaveAccessibleDescription(reason);
  });

  it("allows booking an event with seats that has not started", () => {
    render(<EventCard event={makeEvent()} onBook={vi.fn()} />);

    expect(screen.getByRole("button", { name: /book tickets/i })).toBeEnabled();
  });
});
