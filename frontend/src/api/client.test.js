import { afterEach, describe, expect, it, vi } from "vitest";

import { apiRequest, searchEvents, TOKEN_STORAGE_KEY } from "./client.js";

describe("apiRequest", () => {
  afterEach(() => {
    sessionStorage.clear();
    vi.unstubAllGlobals();
  });

  it("attaches the saved bearer token to API requests", async () => {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "session-token");
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: "ok" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    const result = await apiRequest("/events");

    expect(result).toEqual({ status: "ok" });
    expect(fetchMock.mock.calls[0][0]).toBe("/api/events");
    expect(fetchMock.mock.calls[0][1].headers.get("Authorization")).toBe(
      "Bearer session-token",
    );
  });

  it("clears the token and notifies auth state when the API returns 401", async () => {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "expired-token");
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: "Invalid or expired bearer token" }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);
    const onLogout = vi.fn();
    window.addEventListener("auth:logout", onLogout);

    await expect(apiRequest("/events")).rejects.toThrow(
      "Invalid or expired bearer token",
    );

    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    expect(onLogout).toHaveBeenCalledTimes(1);
    window.removeEventListener("auth:logout", onLogout);
  });

  it("sends combined event filters to the search endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response("[]", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    await searchEvents({ name: "jazz night", category: "concert", min_price: "20.00" });

    const requestUrl = new URL(fetchMock.mock.calls[0][0], window.location.origin);
    expect(requestUrl.pathname).toBe("/api/events/search");
    expect(Object.fromEntries(requestUrl.searchParams)).toEqual({
      name: "jazz night",
      category: "concert",
      min_price: "20.00",
    });
  });
});
