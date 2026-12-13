export const TOKEN_STORAGE_KEY = "event-ticketing-access-token";

export class ApiError extends Error {
  constructor(message, status, details = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

function messageFromPayload(payload, status) {
  if (typeof payload?.detail === "string") return payload.detail;
  if (Array.isArray(payload?.detail)) {
    return payload.detail.map((issue) => issue.msg).filter(Boolean).join(" ");
  }
  return `The request failed (${status}). Please try again.`;
}

export async function apiRequest(path, options = {}) {
  const { body, headers = {}, ...requestOptions } = options;
  const requestHeaders = new Headers(headers);
  requestHeaders.set("Accept", "application/json");

  if (body !== undefined) requestHeaders.set("Content-Type", "application/json");

  const token = sessionStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) requestHeaders.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`/api${path}`, {
    ...requestOptions,
    headers: requestHeaders,
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });

  if (response.status === 401) {
    sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    window.dispatchEvent(new Event("auth:logout"));
  }

  const payload =
    response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(messageFromPayload(payload, response.status), response.status, payload);
  }
  return payload;
}

export function registerAccount(credentials) {
  return apiRequest("/auth/register", { method: "POST", body: credentials });
}

export function loginAccount(credentials) {
  return apiRequest("/auth/login", { method: "POST", body: credentials });
}

export function getCurrentUser() {
  return apiRequest("/auth/me");
}

export function listMyBookings() {
  return apiRequest("/bookings/me");
}

export function bookEvent(eventId, tickets) {
  return apiRequest(`/events/${eventId}/book`, { method: "POST", body: { tickets } });
}

export function cancelBooking(bookingId) {
  return apiRequest(`/bookings/${bookingId}/cancel`, { method: "POST" });
}

export function createEvent(event) {
  return apiRequest("/events", { method: "POST", body: event });
}

export function updateEvent(eventId, event) {
  return apiRequest(`/events/${eventId}`, { method: "PUT", body: event });
}

export function deleteEvent(eventId) {
  return apiRequest(`/events/${eventId}`, { method: "DELETE" });
}

export function addEventSeats(eventId, seats) {
  return apiRequest(`/events/${eventId}/add-seats`, {
    method: "POST",
    body: { seats },
  });
}

export function searchEvents(filters = {}) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== null && value !== "") query.set(key, value);
  }
  const queryString = query.toString();
  return apiRequest(`/events/search${queryString ? `?${queryString}` : ""}`);
}
