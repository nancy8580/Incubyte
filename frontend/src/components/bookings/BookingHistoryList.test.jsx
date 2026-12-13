import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { BookingHistoryList } from "./BookingHistoryList.jsx";

const future = new Date(Date.now() + 86_400_000).toISOString();
const past = "2020-01-01T12:00:00Z";
const eventsById = {
  10: { id: 10, name: "Jazz by the River", starts_at: future, venue: "Riverside Hall" },
  11: { id: 11, name: "Old Theatre Night", starts_at: past, venue: "Grand Theatre" },
};

describe("BookingHistoryList", () => {
  it("offers cancellation only for a confirmed booking before its event starts", () => {
    const bookings = [
      { id: 1, event_id: 10, tickets: 2, total_price: "251.00", status: "confirmed" },
      { id: 2, event_id: 11, tickets: 1, total_price: "50.00", status: "confirmed" },
      { id: 3, event_id: 10, tickets: 1, total_price: "125.50", status: "cancelled" },
    ];
    render(
      <BookingHistoryList
        bookings={bookings}
        eventsById={eventsById}
        onCancel={vi.fn()}
      />,
    );

    expect(screen.getAllByText(/confirmed/i)).toHaveLength(2);
    expect(screen.getByText(/cancelled/i)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /cancel booking/i })).toHaveLength(1);
    expect(screen.getByRole("button", { name: /cancel booking for jazz by the river/i })).toBeInTheDocument();
  });
});
