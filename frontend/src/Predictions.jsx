import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const BUCKETS = [
  { value: "0-5", label: "0-5 runs" },
  { value: "6-10", label: "6-10 runs" },
  { value: "11+", label: "11+ runs" },
];

export default function Predictions({ token }) {
  const [window_, setWindow] = useState(null);
  const [board, setBoard] = useState([]);
  const [picked, setPicked] = useState("");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  const loadAll = () => {
    fetch(`${API}/api/matches/demo/prediction-window`)
      .then((r) => r.json())
      .then(setWindow)
      .catch(() => {});
    fetch(`${API}/api/matches/demo/leaderboard`)
      .then((r) => r.json())
      .then(setBoard)
      .catch(() => {});
  };

  useEffect(() => {
    loadAll();
    const id = setInterval(loadAll, 4000);
    return () => clearInterval(id);
  }, []);

  // Naya over shuru hua to purani pick reset
  const overKey = window_ ? `${window_.innings}-${window_.over}` : "";
  useEffect(() => {
    setPicked("");
    setMsg("");
  }, [overKey]);

  async function submit(bucket) {
    if (!window_) return;
    setBusy(true);
    setMsg("");
    try {
      const res = await fetch(`${API}/api/matches/demo/predictions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          innings: window_.innings,
          over: window_.over,
          bucket,
        }),
      });
      const data = await res.json();
      if (res.status === 201) {
        setPicked(bucket);
        setMsg("Prediction already locekd!");
      } else if (res.status === 409) {
        setMsg(typeof data.detail === "string" ? data.detail : "Prediction for this over is locekd in...");
      } else {
        setMsg("Something is wrong try again");
      }
    } catch {
      setMsg("Server could not connect");
    } finally {
      setBusy(false);
      loadAll();
    }
  }

  return (
    <section className="card">
      <p className="section-title">Predictions</p>

      {window_ ? (
        <>
          <p className="score-meta">
            Innings {window_.innings}, Over {window_.over + 1} is to be predicted..
          </p>
          <div className="bucket-row" role="group" aria-label="Runs prediction">
            {BUCKETS.map((b) => (
              <button
                key={b.value}
                type="button"
                className={`bucket-btn ${picked === b.value ? "picked" : ""}`}
                onClick={() => submit(b.value)}
                disabled={busy || !!picked}
                aria-pressed={picked === b.value}
              >
                {b.label}
              </button>
            ))}
          </div>
          {msg && <p className="auth-error" role="status">{msg}</p>}
        </>
      ) : (
        <p className="loading">Prediction window is loading...</p>
      )}

      <p className="section-title" style={{ marginTop: 16 }}>Leaderboard</p>
      {board.length === 0 ? (
        <p className="empty">No points for now.</p>
      ) : (
        <ol className="board">
          {board.map((row, i) => (
            <li key={row.name + i}>
              <span>{row.name}</span>
              <b>{row.points}</b>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}