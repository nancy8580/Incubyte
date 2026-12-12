export function StateMessage({ title, message, actionLabel, onAction, kind = "empty" }) {
  return (
    <section className={`state-message state-${kind}`} role={kind === "error" ? "alert" : undefined}>
      <span className="state-icon" aria-hidden="true">{kind === "error" ? "!" : "✳"}</span>
      <h3>{title}</h3>
      <p>{message}</p>
      {actionLabel && <button className="button button-dark" onClick={onAction} type="button">{actionLabel}</button>}
    </section>
  );
}
