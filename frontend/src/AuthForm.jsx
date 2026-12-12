import { useState } from "react";
import { api } from "./api.js";

const input = "w-full rounded-lg border border-slate-300 p-3";

export default function AuthForm({ onLogin }) {
  const [isNew, setIsNew] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    const fields = Object.fromEntries(new FormData(event.target));
    try {
      if (isNew) await api("/auth/register", { method: "POST", body: fields });
      const { email, password } = fields;
      const data = await api("/auth/login", { method: "POST", body: { email, password } });
      localStorage.setItem("token", data.access_token);
      onLogin();
    } catch (failure) {
      setError(failure.message);
    }
  }

  return (
    <form onSubmit={submit} className="mx-auto mt-16 max-w-sm space-y-4 rounded-2xl bg-white p-8 shadow-lg">
      <h1 className="text-2xl font-bold">{isNew ? "Create account" : "Welcome back"}</h1>
      {isNew && <input className={input} name="name" placeholder="Name" required />}
      <input className={input} name="email" type="email" placeholder="Email" required />
      <input className={input} name="password" type="password" placeholder="Password" required />
      {isNew && (
        <p className="text-sm text-slate-500">8+ characters with upper, lower, number and symbol.</p>
      )}
      {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
      <button className="w-full rounded-lg bg-indigo-600 p-3 font-semibold text-white hover:bg-indigo-700">
        {isNew ? "Register" : "Log in"}
      </button>
      <button type="button" className="w-full text-sm text-indigo-600" onClick={() => setIsNew(!isNew)}>
        {isNew ? "I already have an account" : "Create a new account"}
      </button>
    </form>
  );
}
