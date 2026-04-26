import "./globals.css";

export const metadata = {
  title: "Voice Healthcare Agent (non-clinical)",
  description: "Scheduling assistant for outpatient clinics",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
