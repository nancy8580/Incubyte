import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { BookingDialog } from "./BookingDialog.jsx";

const event = {
  id: 8,
  name: "Jazz by the River",
  ticket_price: "125.50",
  seats_available: 3,
};

describe("BookingDialog", () => {
  it.each(["0", "1.5", "4"])("rejects ticket quantity %s", async (quantity) => {
    const user = userEvent.setup();
    const onConfirm = vi.fn();
    render(<BookingDialog event={event} onConfirm={onConfirm} onClose={vi.fn()} />);

    fireEvent.change(screen.getByLabelText(/number of tickets/i), {
      target: { value: quantity },
    });
    await user.click(screen.getByRole("button", { name: /confirm booking/i }));

    expect(screen.getByRole("alert")).toHaveTextContent("Choose a whole number from 1 to 3.");
    expect(onConfirm).not.toHaveBeenCalled();
  });

  it("shows the updated total before confirming the quantity", async () => {
    const user = userEvent.setup();
    const onConfirm = vi.fn();
    render(<BookingDialog event={event} onConfirm={onConfirm} onClose={vi.fn()} />);

    await user.clear(screen.getByLabelText(/number of tickets/i));
    await user.type(screen.getByLabelText(/number of tickets/i), "2");

    expect(screen.getByText("Total: ₹251.00")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /confirm booking/i }));
    expect(onConfirm).toHaveBeenCalledWith(2);
  });
});
