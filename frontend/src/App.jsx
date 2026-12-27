import { useEffect, useRef, useState } from "react";
import Auth from "./auth";
import ChatPanel from "./ChatPanel";
import Predictions from "./Predictions";
import AskPanel from "./AskPanel";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const WS = API.replace(/^http/, "ws");

function Live({ token }) {
  const [balls, setBalls] = useState([]);
  const [score, setScore] = useState(null);
  const [status, setStatus] = useState("connecting");
  const lastSeqRef = useRef(0);

  const latestSeq = balls[0]?.seq ?? 0;

  // Live feed: WebSocket + reconnect with since=lastSeq
  useEffect(() => {
    let ws, retry = 0, stopped = false, timer;
    const connect = () => {
      ws = new WebSocket(`${WS}/ws?matchId=demo&since=${lastSeqRef.current}`);
      ws.onopen = () => { retry = 0; setStatus("live"); };
      ws.onmessage = (e) => {
        const m = JSON.parse(e.data);
        if (m.seq <= lastSeqRef.current) return; // duplicate guard
        lastSeqRef.current = m.seq;
        setBalls((prev) => [m, ...prev].slice(0, 60));
      };
      ws.onclose = () => {
        if (stopped) return;
        setStatus("reconnecting");
        timer = setTimeout(connect, Math.min(1000 * 2 ** retry++, 15000));
      };
    };
    connect();
    return () => { stopped = true; clearTimeout(timer); ws?.close(); };
  }, []);

  // Scoreboard: har nayi ball (naya seq) pe fresh score
  useEffect(() => {
    if (!latestSeq) return;
    fetch(`${API}/api/matches/demo/scoreboard`)
      .then((r) => r.json())
      .then(setScore)
      .catch(() => {});
  }, [latestSeq]);

  // Current over ki balls (latest first ki wajah se reverse karke left-to-right)
  const cur = balls[0];
  const thisOver = cur
    ? balls.filter((b) => b.innings === cur.innings && b.over === cur.over).reverse()
    : [];

  const chipClass = (b) => {
    if (b.wicket) return "wicket";
    if (b.runs === 6) return "six";
    if (b.runs === 4) return "four";
    if (b.runs === 0 && !b.extras) return "dot";
    return "";
  };

  const chipLabel = (b) => {
    if (b.wicket) return "W";
    if (b.extras) return b.extras === "wide" ? "Wd" : "Nb";
    return b.runs;
  };

  return (
    <main className="app">
      <header className="header">
        <h1>Krikbuzz Live</h1>
        <span className={`badge ${status}`}>{status}</span>
      </header>

      <section className="card" aria-live="polite">
        <p className="section-title">India vs Australia (Demo)</p>
        {score ? (
          <>
            <p className="score">{score.runs}/{score.wickets}</p>
            <div className="score-meta">
              <span>Overs {score.overs}</span>
              <span>RR {score.run_rate}</span>
            </div>
            <div className="over-row">
              {thisOver.map((b) => (
                <span key={b.seq} className={`ball-chip sm ${chipClass(b)}`}>{chipLabel(b)}</span>
              ))}
            </div>
          </>
        ) : (
          <p className="loading">Score loading......</p>
        )}
      </section>

      <section className="card">
        <p className="section-title">Ball by ball</p>
        {balls.length === 0 && <p className="empty">No current ball</p>}
        {balls.map((b) => (
          <div className="ball-row" key={b.seq}>
            <div className={`ball-chip ${chipClass(b)}`} aria-label={`Ball ${b.over}.${b.ball_in_over + 1}`}>
              {chipLabel(b)}
            </div>
            <div className="ball-text">
              <div className="ball-title">
                <b>{b.over}.{b.ball_in_over + 1}</b> · {b.wicket ? "Wicket" : `${b.runs} run`}
              </div>
              {b.commentary && <div className="ball-comm">{b.commentary}</div>}
            </div>
          </div>
        ))}
      </section>
      <Predictions token={token} />
      <AskPanel />
      <ChatPanel token={token} />
    </main>
  );
}

export default function App() {
  const [auth, setAuth] = useState(() => {
    const token = localStorage.getItem("kb_token");
    const user = localStorage.getItem("kb_user");
    return token && user ? { token, user: JSON.parse(user) } : null;
  });

  const logout = () => {
    localStorage.removeItem("kb_token");
    localStorage.removeItem("kb_user");
    setAuth(null);
  };

  if (!auth) return <Auth onAuth={setAuth} />;

  return (
    <>
      <div className="user-bar">
        <span>Hi, {auth.user.name}</span>
        <button type="button" onClick={logout}>Logout</button>
      </div>
      <Live token={auth.token} />
    </>
  );
}