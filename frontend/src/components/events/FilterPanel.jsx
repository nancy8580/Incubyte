import { useState } from "react";

const EMPTY_FILTERS = {
  name: "",
  venue: "",
  category: "",
  from: "",
  to: "",
  min_price: "",
  max_price: "",
};

function localDateBoundary(value, endOfDay = false) {
  if (!value) return "";
  const time = endOfDay ? "T23:59:59.999" : "T00:00:00";
  return new Date(`${value}${time}`).toISOString();
}

function normalizedFilters(draft) {
  const result = {};
  if (draft.name.trim()) result.name = draft.name.trim();
  if (draft.venue.trim()) result.venue = draft.venue.trim();
  if (draft.category) result.category = draft.category;
  if (draft.from) result.from = localDateBoundary(draft.from);
  if (draft.to) result.to = localDateBoundary(draft.to, true);
  if (draft.min_price !== "") result.min_price = draft.min_price;
  if (draft.max_price !== "") result.max_price = draft.max_price;
  return result;
}

export function FilterPanel({ onSearch, isSearching = false }) {
  const [draft, setDraft] = useState(EMPTY_FILTERS);

  function update(field, value) {
    setDraft((current) => ({ ...current, [field]: value }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    onSearch(normalizedFilters(draft));
  }

  function clearFilters() {
    setDraft(EMPTY_FILTERS);
  }

  return (
    <form className="filter-panel" onSubmit={handleSubmit}>
      <div className="filter-heading">
        <div>
          <p className="eyebrow">Find your next moment</p>
          <h2>Make it your kind of night</h2>
        </div>
        <button className="text-button" type="button" onClick={clearFilters}>Clear filters</button>
      </div>
      <div className="filter-grid">
        <div className="field">
          <label htmlFor="filter-name">Event name</label>
          <input id="filter-name" placeholder="Try jazz, design, finals…" value={draft.name} onChange={(event) => update("name", event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="filter-venue">Venue</label>
          <input id="filter-venue" placeholder="Neighbourhood or venue" value={draft.venue} onChange={(event) => update("venue", event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="filter-category">Category</label>
          <select id="filter-category" value={draft.category} onChange={(event) => update("category", event.target.value)}>
            <option value="">All categories</option>
            <option value="concert">Concert</option>
            <option value="conference">Conference</option>
            <option value="sports">Sports</option>
            <option value="theatre">Theatre</option>
          </select>
        </div>
        <div className="field">
          <label htmlFor="filter-from">From</label>
          <input id="filter-from" type="date" value={draft.from} onChange={(event) => update("from", event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="filter-to">To</label>
          <input id="filter-to" type="date" min={draft.from || undefined} value={draft.to} onChange={(event) => update("to", event.target.value)} />
        </div>
        <div className="price-fields">
          <div className="field">
            <label htmlFor="filter-min-price">Minimum price</label>
            <input id="filter-min-price" type="number" min="0" step="0.01" placeholder="₹0" value={draft.min_price} onChange={(event) => update("min_price", event.target.value)} />
          </div>
          <div className="field">
            <label htmlFor="filter-max-price">Maximum price</label>
            <input id="filter-max-price" type="number" min="0" step="0.01" placeholder="Any" value={draft.max_price} onChange={(event) => update("max_price", event.target.value)} />
          </div>
        </div>
      </div>
      <div className="filter-actions">
        <p className="filter-note">Every filter can be combined. Dates use your local timezone.</p>
        <button className="button button-dark" disabled={isSearching} type="submit">
          {isSearching ? "Searching…" : "Search events"}
          <span aria-hidden="true">↗</span>
        </button>
      </div>
    </form>
  );
}
