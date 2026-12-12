import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { LoginForm } from "../components/auth/LoginForm.jsx";
import { AuthFooterLink, AuthLayout } from "../components/layout/AuthLayout.jsx";
import { useAuth } from "../auth/AuthContext.jsx";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function handleLogin(credentials) {
    setPending(true);
    setError("");
    try {
      await login(credentials);
      const destination = location.state?.from?.pathname || "/dashboard";
      navigate(destination, { replace: true });
    } catch (loginError) {
      setError(loginError.message);
    } finally {
      setPending(false);
    }
  }

  return (
    <AuthLayout
      title="Welcome back."
      subtitle="Sign in and find something worth looking forward to."
      footer={<AuthFooterLink prompt="New around here?" label="Create an account" to="/register" />}
    >
      {location.state?.message && <p className="success-message" role="status">{location.state.message}</p>}
      <LoginForm onSubmit={handleLogin} error={error} pending={pending} />
    </AuthLayout>
  );
}
