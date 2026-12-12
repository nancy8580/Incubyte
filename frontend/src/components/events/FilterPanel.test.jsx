import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { FilterPanel } from "./FilterPanel.jsx";

describe("FilterPanel", () => {
  it("submits any selected filters together using API parameter names", async () => {
    const user = userEvent.setup();
    const onSearch = vi.fn();
    render(<FilterPanel onSearch={onSearch} />);

    await user.type(screen.getByLabelText(/event name/i), " jazz ");
    await user.type(screen.getByLabelText(/^venue$/i), "Riverside Hall");
    await user.selectOptions(screen.getByLabelText(/category/i), "concert");
    await user.type(screen.getByLabelText(/minimum price/i), "10");
    await user.type(screen.getByLabelText(/maximum price/i), "75.50");
    await user.click(screen.getByRole("button", { name: /search events/i }));

    expect(onSearch).toHaveBeenCalledWith({
      name: "jazz",
      venue: "Riverside Hall",
      category: "concert",
      min_price: "10",
      max_price: "75.50",
    });
  });

  it("clears filters after the clear action", async () => {
    const user = userEvent.setup();
    const onSearch = vi.fn();
    render(<FilterPanel onSearch={onSearch} />);

    await user.type(screen.getByLabelText(/event name/i), "Jazz");
    await user.click(screen.getByRole("button", { name: /clear filters/i }));
    await user.click(screen.getByRole("button", { name: /search events/i }));

    expect(screen.getByLabelText(/event name/i)).toHaveValue("");
    expect(onSearch).toHaveBeenCalledWith({});
  });
});
