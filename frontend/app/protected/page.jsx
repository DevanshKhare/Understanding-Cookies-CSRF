"use client";
import { useEffect, useState } from "react";
import api from "@/utils/api";

export default function ProtectedPage() {
  const [msg, setMsg] = useState("loading...");

  useEffect(() => {
    api.get("/me")
      .then(res => setMsg(JSON.stringify(res.data)))
      .catch(err => setMsg("Not authenticated: " + (err.response?.data?.detail || err.message)));
  }, []);

  const update = async () => {
    try {
      const res = await api.post("/update-profile", { hello: "world" });
      alert(JSON.stringify(res.data));
    } catch (err) {
      alert(err.response?.data?.detail || err.message);
    }
  };

  const logout = async () => {
    await api.post("/logout");
    alert("Logged out");
    setMsg("logged out");
  };

  return (
    <div style={{ padding: 20 }}>
      <h2>Protected</h2>
      <div>{msg}</div>
      <button onClick={update}>POST update-profile (CSRF protected)</button>
      <button onClick={logout} style={{ marginLeft: 10 }}>Logout</button>
    </div>
  );
}
