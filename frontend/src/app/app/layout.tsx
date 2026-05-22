import type { PropsWithChildren } from "react";

import { AppShell } from "@/features/layout/app-shell";

export default function AppLayout({ children }: PropsWithChildren) {
  return <AppShell>{children}</AppShell>;
}
