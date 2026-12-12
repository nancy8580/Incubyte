import { useState } from "react";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function RegisterForm({ onSubmit, error = "", pending = false }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [validation, setValidation] = useState({});

  async function handleSubmit(event) {
    event.preventDefault();
    const nextValidation = {};
    const normalizedEmail = email.trim();
    if (!EMAIL_PATTERN.test(normalizedEmail)) {
      nextValidation.email = "Enter a valid email address.";
    }
    if (password.length < 8) {
      nextValidation.password = "Password must be at least 8 characters.";
    }
    if (new TextEncoder().encode(password).length > 72) {
      nextValidation.password = "Password must be no more than 72 UTF-8 bytes.";
    }
    if (confirmPassword !== password) {
      nextValidation.confirmPassword = "Passwords do not match.";
    }
    setValidation(nextValidation);
    if (Object.keys(nextValidation).length > 0) return;
    await onSubmit({ email: normalizedEmail, password });
  }

  return (
    <form className="form-stack" noValidate onSubmit={handleSubmit}>
      {error && <div className="form-alert" role="alert">{error}</div>}
      <div className="field">
        <label htmlFor="register-email">Email address</label>
        <input id="register-email" type="email" autoComplete="email" value={email} aria-invalid={Boolean(validation.email)} aria-describedby={validation.email ? "register-email-error" : undefined} onChange={(event) => setEmail(event.target.value)} />
        {validation.email && <p className="field-error" id="register-email-error">{validation.email}</p>}
      </div>
      <div className="field">
        <label htmlFor="register-password">Password</label>
        <input id="register-password" type="password" autoComplete="new-password" value={password} aria-invalid={Boolean(validation.password)} aria-describedby={validation.password ? "register-password-error" : undefined} onChange={(event) => setPassword(event.target.value)} />
        <p className="field-hint">Use at least 8 characters.</p>
        {validation.password && <p className="field-error" id="register-password-error">{validation.password}</p>}
      </div>
      <div className="field">
        <label htmlFor="register-confirm-password">Confirm password</label>
        <input id="register-confirm-password" type="password" autoComplete="new-password" value={confirmPassword} aria-invalid={Boolean(validation.confirmPassword)} aria-describedby={validation.confirmPassword ? "register-confirm-password-error" : undefined} onChange={(event) => setConfirmPassword(event.target.value)} />
        {validation.confirmPassword && <p className="field-error" id="register-confirm-password-error">{validation.confirmPassword}</p>}
      </div>
      <button className="button button-primary button-wide w-full" disabled={pending} type="submit">
        {pending ? "Creating account…" : "Create account"}
      </button>
    </form>
  );
}
