import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App.jsx";
import { AuthProvider } from "./auth/AuthContext.jsx";
import { TOKEN_STORAGE_KEY } from "./api/client.js";
import { ToastProvider } from "./components/shared/ToastProvider.jsx";

describe("protected routes", () => {
  afterEach(() => {
    sessionStorage.clear();
    vi.unstubAllGlobals();
  });

  it("sends an unauthenticated dashboard visitor to sign in", async () => {
    sessionStorage.clear();
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <ToastProvider>
          <AuthProvider>
            <App />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );

    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
  });

  it("logs out and redirects to login after a protected request returns 401", async () => {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "expired-token");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Invalid or expired bearer token" }), {
          status: 401,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <ToastProvider>
          <AuthProvider>
            <App />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );

    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    expect(sessionStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
  });

  it("keeps admin controls hidden and blocks the admin page for a regular user", async () => {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, "regular-user-token");
    vi.stubGlobal(
      "fetch",
      vi.fn((url) => {
        if (url === "/api/auth/me") {
          return Promise.resolve(
            new Response(JSON.stringify({ id: 4, email: "member@example.com", role: "user" }), {
              status: 200,
              headers: { "Content-Type": "application/json" },
            }),
          );
        }
        if (url.startsWith("/api/events/search")) {
          return Promise.resolve(new Response("[]", { status: 200 }));
        }
        throw new Error(`Unexpected request: ${url}`);
      }),
    );
    render(
      <MemoryRouter initialEntries={["/admin/events"]}>
        <ToastProvider>
          <AuthProvider>
            <App />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>,
    );

    expect(await screen.findByRole("heading", { name: /coming up near you/i })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /manage events/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /create an event/i })).not.toBeInTheDocument();
  });
});
