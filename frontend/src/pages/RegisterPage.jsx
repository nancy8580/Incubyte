import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { RegisterForm } from "../components/auth/RegisterForm.jsx";
import { AuthFooterLink, AuthLayout } from "../components/layout/AuthLayout.jsx";
import { useAuth } from "../auth/AuthContext.jsx";

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function handleRegister(credentials) {
    setPending(true);
    setError("");
    try {
      await register(credentials);
      navigate("/login", {
        replace: true,
        state: { message: "Your account is ready. Sign in to explore events." },
      });
    } catch (registrationError) {
      setError(registrationError.message);
    } finally {
      setPending(false);
    }
  }

  return (
    <AuthLayout
      title="Find your people."
      subtitle="One account opens the door to all the good stuff."
      footer={<AuthFooterLink prompt="Already have an account?" label="Sign in" to="/login" />}
    >
      <RegisterForm onSubmit={handleRegister} error={error} pending={pending} />
    </AuthLayout>
  );
}
