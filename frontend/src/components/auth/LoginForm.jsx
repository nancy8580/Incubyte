import { useState } from "react";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function LoginForm({ onSubmit, error = "", pending = false }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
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
    setValidation(nextValidation);
    if (Object.keys(nextValidation).length > 0) return;

    await onSubmit({ email: normalizedEmail, password });
  }

  return (
    <form className="form-stack" noValidate onSubmit={handleSubmit}>
      {error && <div className="form-alert" role="alert">{error}</div>}
      <div className="field">
        <label htmlFor="login-email">Email address</label>
        <input
          id="login-email"
          type="email"
          autoComplete="email"
          value={email}
          aria-invalid={Boolean(validation.email)}
          aria-describedby={validation.email ? "login-email-error" : undefined}
          onChange={(event) => setEmail(event.target.value)}
        />
        {validation.email && <p className="field-error" id="login-email-error">{validation.email}</p>}
      </div>
      <div className="field">
        <label htmlFor="login-password">Password</label>
        <input
          id="login-password"
          type="password"
          autoComplete="current-password"
          value={password}
          aria-invalid={Boolean(validation.password)}
          aria-describedby={validation.password ? "login-password-error" : undefined}
          onChange={(event) => setPassword(event.target.value)}
        />
        {validation.password && <p className="field-error" id="login-password-error">{validation.password}</p>}
      </div>
      <button className="button button-primary button-wide w-full" disabled={pending} type="submit">
        {pending ? "Signing in…" : "Sign in"}
      </button>
    </form>
  );
}
