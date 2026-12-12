import { Link } from "react-router-dom";

import { BrandMark } from "../components/layout/BrandMark.jsx";

export function NotFoundPage() {
  return (
    <main className="not-found-page">
      <BrandMark />
      <p className="eyebrow">A WRONG TURN</p>
      <h1>This page missed the invite.</h1>
      <p>That address doesn’t lead to an event we can find.</p>
      <Link className="button button-dark" to="/dashboard">Back to the good stuff</Link>
    </main>
  );
}
