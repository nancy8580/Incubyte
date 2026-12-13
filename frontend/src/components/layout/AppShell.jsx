import { Link } from "react-router-dom";

import { BrandMark } from "./BrandMark.jsx";

export function AppShell({ children, onLogout, isAdmin = false }) {
  return (
    <div className="app-background">
      <header className="site-header flex items-center justify-between">
        <BrandMark />
        <nav aria-label="Main navigation" className="site-nav">
          <Link to="/dashboard">Events</Link>
          <Link to="/bookings">My bookings</Link>
          {isAdmin && <Link to="/admin/events">Manage events</Link>}
        </nav>
        <button className="button button-outline" onClick={onLogout} type="button">Sign out</button>
      </header>
      {children}
      <footer className="site-footer">
        <BrandMark compact />
        <span>Make room for a good night.</span>
        <span>GATHER © 2026</span>
      </footer>
    </div>
  );
}
