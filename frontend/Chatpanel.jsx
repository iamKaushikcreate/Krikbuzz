import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function ChatPanel({ token }) {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);

  const load = () =>
    fetch(`${API}/api/matches/demo/chat`)
      .then((r) => r.json())
      .then(setMessages)
      .catch(() => {});

  useEffect(() => {
    load();
    const id = setInterval(load, 4000);
    return () => clearInterval(id);
  }, []);

  async function send(e) {
    e.preventDefault();
    const clean = text.trim();
    if (!clean) return;
    setError("");
    setSending(true);
    try {
      const res = await fetch(`${API}/api/matches/demo/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ text: clean }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(
          typeof data.detail === "string" ? data.detail : "Message check karo (max 280 characters)"
        );
      }
      setText("");
      load();
    } catch (err) {
      setError(err.message || "Message nahi gaya");
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="card">
      <p className="section-title">Fan chat</p>

      <div className="chat-list" aria-live="polite">
        {messages.length === 0 && <p className="empty">Abhi koi message nahi hai.</p>}
        {messages.map((m) => (
          <div className="chat-msg" key={m.id}>
            <b>{m.user}</b>
            <span>{m.text}</span>
          </div>
        ))}
      </div>

      <form onSubmit={send} className="chat-form">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          maxLength={280}
          placeholder="Kuch likho..."
          aria-label="Chat message"
        />
        <button type="submit" disabled={sending || !text.trim()}>
          {sending ? "..." : "Send"}
        </button>
      </form>

      {error && <p className="auth-error" role="alert">{error}</p>}
    </section>
  );
}