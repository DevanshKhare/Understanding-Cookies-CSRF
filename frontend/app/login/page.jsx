"use client";
import { useState } from "react";
import api from "@/utils/api";
import Cookies from "js-cookie";

export default function LoginPage() {
  const [form, setForm] = useState({ username: "", password: "" });

  const submit = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post("/login", form);
      // CSRF cookie is set by server and we also returned it in body
      // But to be safe, we can set a local copy (not necessary if cookie is set)
      if (res.data.csrf_token) Cookies.set("csrf_token", res.data.csrf_token);
      alert("Logged in");
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    }
  };

  return (
    <form onSubmit={submit} style={{ padding: 20 }}>
      <h2>Login</h2>
      <input placeholder="username" value={form.username} onChange={e=>setForm({...form, username:e.target.value})} />
      <br />
      <input placeholder="password" type="password" value={form.password} onChange={e=>setForm({...form, password:e.target.value})} />
      <br />
      <button type="submit">Login</button>
    </form>
  );
}
