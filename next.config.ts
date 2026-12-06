import type { NextConfig } from "next";

const securityHeaders = [
  // Prevents MIME-type sniffing
  { key: "X-Content-Type-Options", value: "nosniff" },
  // Disallows embedding in iframes
  { key: "X-Frame-Options", value: "DENY" },
  // Minimal referrer information to external origins
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  // Explicitly allow camera (required for PWA on some browsers)
  { key: "Permissions-Policy", value: "camera=(self)" },
];

const nextConfig: NextConfig = {
  // CSS direkt ins HTML statt als blockierende Datei (schnellerer erster Seitenaufbau).
  experimental: { inlineCss: true },
  // Vorschaubilder (Open Graph) lesen Schriften und Logo aus dem Repository.
  outputFileTracingIncludes: {
    // Schlüssel mit und ohne Routengruppe, damit es unabhängig von der Schreibweise der Next-Version greift.
    "/zeitung/og/[art]/[id]": ["./lib/zeitung/schriften/*.ttf", "./public/icons/gazet-logo-weiss.png"],
    "/(zeitung)/zeitung/og/[art]/[id]": ["./lib/zeitung/schriften/*.ttf", "./public/icons/gazet-logo-weiss.png"],
  },
  images: {
    // Dossier-Bilder (frei lizenziert) vom Daten-Branch; ausgeliefert über die eigene Domain.
    remotePatterns: [
      { protocol: "https", hostname: "raw.githubusercontent.com", pathname: "/arnimrohne/mur_lens/zeitung-daten/bilder/**" },
    ],
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: securityHeaders,
      },
    ];
  },
};

export default nextConfig;
