import { AuthShell } from "@/features/auth/auth-shell";
import { RegisterForm } from "@/features/auth/register-form";

export default function RegisterPage() {
  return (
    <AuthShell
      title="Create your account"
      subtitle="Register through the existing backend, then go straight into the app."
      alternateHref="/login"
      alternateLabel="Already registered? Login here."
    >
      <RegisterForm />
    </AuthShell>
  );
}
