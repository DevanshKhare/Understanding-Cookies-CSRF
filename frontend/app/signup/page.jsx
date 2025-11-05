"use client";
import { useState } from "react";
import api from "@/utils/api";

export default function SignupPage() {
  const [form, setForm] = useState({ username: "", password: "" });

  const submit = async (e) => {
    e.preventDefault();
    try {
      await api.post("/signup", form);
      alert("Signup OK. Please login.");
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    }
  };

  return (
    <form onSubmit={submit} style={{ padding: 20 }}>
      <h2>Signup</h2>
      <input placeholder="username" value={form.username} onChange={e=>setForm({...form, username:e.target.value})} />
      <br />
      <input placeholder="password" type="password" value={form.password} onChange={e=>setForm({...form, password:e.target.value})} />
      <br />
      <button type="submit">Signup</button>
    </form>
  );
}
