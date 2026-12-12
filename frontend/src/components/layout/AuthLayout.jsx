import { Link } from "react-router-dom";

import { BrandMark } from "./BrandMark.jsx";

export function AuthLayout({ title, subtitle, children, footer }) {
  return (
    <main className="auth-page">
      <section className="auth-story" aria-label="About Gather">
        <div className="auth-story-top"><BrandMark /></div>
        <div className="auth-story-copy">
          <p className="eyebrow eyebrow-light">A little more out there</p>
          <h1>Good things happen when we show up.</h1>
          <p>Find the music, ideas, and moments you’ll be talking about tomorrow.</p>
          <div className="story-stamp" aria-hidden="true">
            <span>MAKE</span><span>IT</span><strong>COUNT</strong>
          </div>
        </div>
        <div className="auth-story-bottom"><span>YOUR CITY, YOUR PEOPLE</span><span>01 — 04</span></div>
      </section>
      <section className="auth-panel">
        <div className="auth-mobile-brand"><BrandMark compact /></div>
        <div className="auth-card">
          <p className="eyebrow">WELCOME TO GATHER</p>
          <h2>{title}</h2>
          <p className="auth-subtitle">{subtitle}</p>
          {children}
          <div className="auth-footer">{footer}</div>
        </div>
        <p className="auth-legal">By continuing, you agree to make some good memories.</p>
      </section>
    </main>
  );
}

export function AuthFooterLink({ prompt, label, to }) {
  return <p>{prompt} <Link to={to}>{label}</Link></p>;
}
