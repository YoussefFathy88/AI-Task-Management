import type { PropsWithChildren } from "react";

import { ProtectedShell } from "@/features/auth/protected-shell";

export default function AppLayout({ children }: PropsWithChildren) {
  return <ProtectedShell>{children}</ProtectedShell>;
}
