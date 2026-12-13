import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { BookingHistoryList } from "./BookingHistoryList.jsx";

const future = new Date(Date.now() + 86_400_000).toISOString();
const past = "2020-01-01T12:00:00Z";
describe("BookingHistoryList", () => {
  it("offers cancellation only for a confirmed booking before its event starts", () => {
    const bookings = [
      { id: 1, event_id: 10, event_name: "Jazz by the River", event_venue: "Riverside Hall", event_starts_at: future, tickets: 2, total_price: "251.00", status: "confirmed", booked_at: future },
      { id: 2, event_id: 11, event_name: "Old Theatre Night", event_venue: "Grand Theatre", event_starts_at: past, tickets: 1, total_price: "50.00", status: "confirmed", booked_at: future },
      { id: 3, event_id: 10, event_name: "Jazz by the River", event_venue: "Riverside Hall", event_starts_at: future, tickets: 1, total_price: "125.50", status: "cancelled", booked_at: future },
    ];
    render(
      <BookingHistoryList
        bookings={bookings}
        onCancel={vi.fn()}
      />,
    );

    expect(screen.getAllByText(/confirmed/i)).toHaveLength(2);
    expect(screen.getByText(/cancelled/i)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /cancel booking/i })).toHaveLength(1);
    expect(screen.getByRole("button", { name: /cancel booking for jazz by the river/i })).toBeInTheDocument();
  });
});
