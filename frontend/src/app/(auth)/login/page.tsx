import { AuthShell } from "@/features/auth/auth-shell";
import { LoginForm } from "@/features/auth/login-form";

export default function LoginPage() {
  return (
    <AuthShell
      title="Welcome back"
      subtitle="Sign in to access your protected task workspace."
      alternateHref="/register"
      alternateLabel="Need an account? Register here."
    >
      <LoginForm />
    </AuthShell>
  );
}
