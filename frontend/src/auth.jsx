import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function Auth({ onAuth }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ email: "", password: "", name: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const isLogin = mode === "login";
      const res = await fetch(`${API}/api/auth/${isLogin ? "login" : "signup"}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(
          isLogin ? { email: form.email, password: form.password } : form
        ),
      });
      const data = await res.json();
      if (!res.ok) {
        // FastAPI validation error ka detail list hota hai
        throw new Error(
          typeof data.detail === "string" ? data.detail : "Check email and password again"
        );
      }
      localStorage.setItem("kb_token", data.token);
      localStorage.setItem("kb_user", JSON.stringify(data.user));
      onAuth(data);
    } catch (err) {
      setError(err.message || "Could not connect to server");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app auth-wrap">
      <section className="card">
        <h1 className="auth-title">Krikbuzz Live</h1>
        <p className="score-meta">
          {mode === "login" ? "Login and wait for match to start" : "Make a new account"}
        </p>

        <form onSubmit={submit} className="auth-form">
          {mode === "signup" && (
            <label>
              Naam
              <input value={form.name} onChange={set("name")} required autoComplete="name" />
            </label>
          )}
          <label>
            Email
            <input type="email" value={form.email} onChange={set("email")} required autoComplete="email" />
          </label>
          <label>
            Password (min 8 characters)
            <input
              type="password"
              value={form.password}
              onChange={set("password")}
              required
              minLength={8}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
            />
          </label>

          {error && <p className="auth-error" role="alert">{error}</p>}

          <button type="submit" className="auth-btn" disabled={loading}>
            {loading ? "Wait..." : mode === "login" ? "Login" : "Signup"}
          </button>
        </form>

        <button
          type="button"
          className="auth-switch"
          onClick={() => { setMode(mode === "login" ? "signup" : "login"); setError(""); }}
        >
          {mode === "login" ? "NEW ACCOUNT? Signup" : "Already have a Account? Login"}
        </button>
      </section>
    </main>
  );
}