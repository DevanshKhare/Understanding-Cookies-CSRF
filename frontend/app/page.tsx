"use client";
import Link from "next/link";

export default function Home() {
  return (
    <main style={{ padding: 20 }}>
      <h1>Auth Demo</h1>
      <nav style={{ display: "flex", gap: 10 }}>
        <Link href="/signup">Signup</Link>
        <Link href="/login">Login</Link>
        <Link href="/protected">Protected</Link>
      </nav>
    </main>
  );
}
