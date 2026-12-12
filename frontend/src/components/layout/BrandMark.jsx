import { Link } from "react-router-dom";

export function BrandMark({ compact = false }) {
  return (
    <Link className={`brand-mark${compact ? " brand-mark-compact" : ""}`} to="/dashboard" aria-label="Gather home">
      <span className="brand-symbol" aria-hidden="true">g</span>
      {!compact && <span className="brand-name">gather<span>.</span></span>}
    </Link>
  );
}
