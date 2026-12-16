"use client";

import { ThemeProvider as NextThemesProvider } from "next-themes";

/**
 * Theme via next-themes, for now always dark (forcedTheme): no toggle, the OS preference and
 * a stored "light" choice are ignored. The light tokens (site.config theme.light) and
 * ThemeToggle are kept; to bring light mode back, drop forcedTheme and put the toggle in Nav.
 * The class is set on <html> by an inline script before first paint, so there is no flash;
 * without JS the CSS default is dark.
 */
export function ThemeProvider({ children }: { children: React.ReactNode }) {
  return (
    <NextThemesProvider
      attribute="class"
      defaultTheme="dark"
      forcedTheme="dark"
      themes={["light", "dark"]}
      storageKey="theme"
      disableTransitionOnChange
    >
      {children}
    </NextThemesProvider>
  );
}
