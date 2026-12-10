import { useEffect, useRef, useState } from "react";

const SUGGESTIONS = [
  { k: "Library", q: "What are the library timings?" },
  { k: "Programmes", q: "Which programmes does KJSIT offer?" },
  { k: "Examination", q: "Who do I contact for the exam cell?" },
  { k: "Curriculum", q: "What is taught in semester III and IV of Computer Engineering?" },
  { k: "Out of scope · should refuse", q: "Who won the cricket world cup?", trap: true },
  { k: "Not in the data · should refuse", q: "What is the hostel fee at KJSIT?", trap: true },
];

function Rich({ text, onCite }) {
  const lines = text.split("\n").filter((l) => l.trim());
  const bullets = lines.filter((l) => /^\s*[•\-*]\s+/.test(l));
  const inline = (s, k) =>
    s.split(/(\[\d+\]|\*\*[^*]+\*\*)/g).map((p, i) => {
      const m = p.match(/^\[(\d+)\]$/);
      if (m) return <button key={k + i} className="cite" onClick={() => onCite(+m[1])}>{m[1]}</button>;
      if (/^\*\*.+\*\*$/.test(p)) return <strong key={k + i}>{p.slice(2, -2)}</strong>;
      return p;
    });
  if (bullets.length === lines.length)
    return <ul>{lines.map((l, i) => <li key={i}>{inline(l.replace(/^\s*[•\-*]\s+/, ""), i)}</li>)}</ul>;
  return <>{lines.map((l, i) => /^\s*[•\-*]\s+/.test(l)
    ? <ul key={i}><li>{inline(l.replace(/^\s*[•\-*]\s+/, ""), i)}</li></ul>
    : <p key={i}>{inline(l, i)}</p>)}</>;
}

function Meter({ v, low }) {
  return <div className={"meter" + (low ? " low" : "")}><i style={{ width: `${Math.round(v * 100)}%` }} /></div>;
}

function Bot({ m, thresholds }) {
  const [open, setOpen] = useState(false);
  const [hl, setHl] = useState(null);
  const refs = useRef({});
  const refused = m.status === "refused";
  const jump = (n) => {
    setOpen(true); setHl(n);
    setTimeout(() => refs.current[n]?.scrollIntoView({ block: "center", behavior: "smooth" }), 60);
    setTimeout(() => setHl(null), 2200);
  };
  return (
    <div className="row">
      <div className="avatar">K</div>
      <div className={"card " + (refused ? "refused" : "answered")}>
        <div className="status">
          <span className={"pill " + (refused ? "no" : "ok")}>{refused ? "REFUSED · NOT GROUNDED" : "GROUNDED ANSWER"}</span>
          {!refused && <span className="pill mut">confidence {Math.round(m.confidence * 100)}%</span>}
          <span className="pill mut">{m.trace.provider}</span>
        </div>
        {refused ? (
          <>
            <div className="refuse-title">I don't know.</div>
            <div className="refuse-sub">
              That isn't covered in the KJSIT information I have, so I won't guess. For anything beyond this, please
              contact the institute directly at <b>info.tech@somaiya.edu</b> or <b>022-44444408</b>.
            </div>
          </>
        ) : (
          <div className="ans"><Rich text={m.answer} onCite={jump} /></div>
        )}
        <button className="toggle" onClick={() => setOpen(!open)}>
          {open ? "▾" : "▸"} {refused ? "Why I refused" : `Sources used (${m.sources.filter((s) => s.cited).length}) & retrieval trace`}
        </button>
        {open && (
          <>
            <div className="trace">
              <div>gate decision: <b>{m.trace.gate}</b></div>
              <div>query terms: <b>{m.trace.query_terms.join(" · ") || "—"}</b></div>
              {thresholds && <div>thresholds: coverage ≥ <b>{thresholds.min_coverage}</b> · bm25 ≥ <b>{thresholds.min_bm25}</b> · unknown terms ≤ <b>{thresholds.max_unseen}</b></div>}
            </div>
            {m.sources.length === 0 && <div className="src"><p>No passage in the knowledge base matched this question.</p></div>}
            {m.sources.map((s) => (
              <div key={s.n} ref={(el) => (refs.current[s.n] = el)}
                   className={"src" + (hl === s.n ? " hl" : "") + (s.cited ? "" : " unused")}>
                <header>
                  <span className="cite">{s.n}</span>
                  <a href={s.url} target="_blank" rel="noreferrer">{s.title} ↗</a>
                  <span className="pill mut">{s.department}</span>
                  {!s.cited && <span className="pill mut">retrieved, not cited</span>}
                </header>
                <p>{s.snippet}</p>
                <div className="mini"><span>keyword coverage {Math.round(s.coverage * 100)}%</span><span>bm25 {s.bm25}</span></div>
                <Meter v={s.coverage} low={s.coverage < (thresholds?.min_coverage ?? 0.5)} />
              </div>
            ))}
          </>
        )}
      </div>
    </div>
  );
}

function Proof({ meta }) {
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);
  const run = async () => {
    setBusy(true);
    try { setData(await (await fetch("/api/eval")).json()); } finally { setBusy(false); }
  };
  return (
    <div className="col proof">
      <div>
        <h2>Does it actually stay grounded?</h2>
        <p className="lead">Run the built-in evaluation: 10 questions the data can answer, and 10 it must refuse. Every answer must cite a retrieved passage; every refusal must say “I don't know”.</p>
      </div>
      <div className="trio">
        <div><b>Grounding</b>Answers may only use retrieved passages and must cite them. Uncited answers are rejected.</div>
        <div><b>Retrieval</b>BM25 over {meta?.chunks ?? "…"} chunks from {meta?.pages ?? "…"} official pages, with abbreviation aliases.</div>
        <div><b>Refusal</b>Three gates: unknown terms, keyword coverage, and the model's own “I_DONT_KNOW”.</div>
      </div>
      <div><button className="run" onClick={run} disabled={busy}>{busy ? "Running 20 questions…" : "▶ Run evaluation"}</button></div>
      {data && (
        <>
          <div className="score"><b>{data.passed}/{data.total}</b><span className="mono">behaved as expected</span></div>
          <table>
            <thead><tr><th>Question</th><th>Expected</th><th>Got</th><th>Why</th></tr></thead>
            <tbody>
              {data.rows.map((r, i) => (
                <tr key={i}>
                  <td className="q">{r.question}</td>
                  <td><span className={"pill " + (r.expected === "answered" ? "ok" : "no")}>{r.expected}</span></td>
                  <td>{r.pass ? "✅" : "❌"} {r.status}</td>
                  <td className="mono">{r.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState("chat");
  const [meta, setMeta] = useState(null);
  const [scope, setScope] = useState([]);
  const [msgs, setMsgs] = useState([]);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef();

  useEffect(() => { fetch("/api/meta").then((r) => r.json()).then(setMeta).catch(() => {}); }, []);
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs, busy]);

  const ask = async (text) => {
    text = (text ?? q).trim();
    if (!text || busy) return;
    setQ(""); setBusy(true);
    setMsgs((m) => [...m, { role: "user", text }]);
    try {
      const r = await fetch("/api/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text, departments: scope.length ? scope : null }),
      });
      const d = await r.json();
      setMsgs((m) => [...m, { role: "bot", ...d }]);
    } catch {
      setMsgs((m) => [...m, { role: "bot", status: "refused", answer: "", sources: [], confidence: 0, trace: { gate: "backend_unreachable", query_terms: [], provider: "—" } }]);
    }
    setBusy(false);
  };
  const toggle = (d) => setScope((s) => (s.includes(d) ? s.filter((x) => x !== d) : [...s, d]));

  return (
    <div className="app">
      <aside className="side">
        <div className="brand">
          <div className="logo">K</div>
          <div><h1>Campus FAQ Agent</h1><p>K J Somaiya Institute of Technology</p></div>
        </div>
        <div className="sec">
          <h3>Answer only from {scope.length ? "" : "(all)"}</h3>
          <div className="chips">
            {(meta?.departments ?? []).map((d) => (
              <button key={d} className={"chip" + (scope.includes(d) ? " on" : "")} onClick={() => toggle(d)}>{d}</button>
            ))}
          </div>
        </div>
        <div className="sec">
          <h3>Knowledge base</h3>
          <div className="stat">
            <div><b>{meta?.pages ?? "–"}</b><span>pages & PDFs</span></div>
            <div><b>{meta?.chunks ?? "–"}</b><span>passages</span></div>
          </div>
        </div>
        <div className="sec">
          <h3>Engine</h3>
          <span className="badge"><i className={"dot" + (meta?.provider === "offline" ? " off" : "")} />
            {meta ? (meta.provider === "offline" ? "Offline extractive mode" : `LLM · ${meta.provider} (free tier)`) : "connecting…"}</span>
        </div>
        <div className="rule"><b>The rule:</b> if the answer isn't in the retrieved KJSIT passages, I say <b>“I don't know”</b> instead of guessing.</div>
      </aside>

      <main className="main">
        <div className="top">
          <div className="tabs">
            <button className={"tab" + (tab === "chat" ? " on" : "")} onClick={() => setTab("chat")}>Ask</button>
            <button className={"tab" + (tab === "proof" ? " on" : "")} onClick={() => setTab("proof")}>Proof</button>
          </div>
          <span className="mono">grounded · cited · refuses</span>
        </div>

        <div className="scroll">
          {tab === "proof" ? <Proof meta={meta} /> : (
            <div className="col">
              {msgs.length === 0 && (
                <div className="hero">
                  <h2>Ask anything about <em>KJSIT</em>.<br />Get answers it can prove.</h2>
                  <p>Every answer cites the official KJSIT page it came from. Ask something it can't know — it will tell you honestly.</p>
                  <div className="suggest">
                    {SUGGESTIONS.map((s) => (
                      <button key={s.q} className={"sug" + (s.trap ? " trap" : "")} onClick={() => ask(s.q)}>
                        <small>{s.k}</small>{s.q}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {msgs.map((m, i) => m.role === "user"
                ? <div key={i} className="row user"><div className="bubble user">{m.text}</div></div>
                : <Bot key={i} m={m} thresholds={meta?.thresholds} />)}
              {busy && <div className="row"><div className="avatar">K</div><div className="card"><div className="typing"><i /><i /><i /></div></div></div>}
              <div ref={end} />
            </div>
          )}
        </div>

        {tab === "chat" && (
          <div className="composer">
            <form className="box" onSubmit={(e) => { e.preventDefault(); ask(); }}>
              <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ask about admissions, programmes, library, exams…" maxLength={500} />
              <button className="send" disabled={busy || !q.trim()} aria-label="Send">↑</button>
            </form>
            <div className="foot">Answers come only from official KJSIT pages. Verify important details with the institute.</div>
          </div>
        )}
      </main>
    </div>
  );
}
