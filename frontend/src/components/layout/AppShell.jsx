import { BrandMark } from "./BrandMark.jsx";

export function AppShell({ children, onLogout }) {
  return (
    <div className="app-background">
      <header className="site-header flex items-center justify-between">
        <BrandMark />
        <div className="header-note"><span className="online-dot" /> YOUR NEXT STORY STARTS HERE</div>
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
