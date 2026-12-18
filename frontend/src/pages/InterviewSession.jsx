import { useCallback, useEffect, useRef, useState } from "react";
import { Navigate, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ArrowRight, Check, Clock, Flag, Info, Save } from "lucide-react";
import { interviewApi } from "../services/endpoints";
import { errorMessage } from "../services/api";
import { useAsync, useDebounced } from "../hooks/useAsync";
import { useUi } from "../context/UiContext";
import { Button, ErrorState, Modal, PageLoading, Spinner } from "../components/ui";
import { TYPE_LABELS, cap, formatTime, wordCount } from "../lib/format";

const TIPS = {
  behavioral: "Use STAR: Situation, Task, Action, Result. Finish with what you learned.",
  technical: "Define the idea, show how it works with a short example, then mention a trade-off.",
  coding: "Explain your approach before details: data structures, steps, complexity and edge cases.",
  hr: "Be honest and specific. Link your motivation to the role.",
  general: "Open with a direct answer, then support it with one concrete example.",
  communication: "Keep sentences short, avoid jargon and check your explanation would make sense to a newcomer.",
};

export default function InterviewSession() {
  const { id } = useParams();
  const { data, loading, error, reload } = useAsync(() => interviewApi.get(id), [id]);
  if (loading) return <PageLoading label="Loading your interview..." />;
  if (error) return <div className="page"><div className="container"><ErrorState message={error} onRetry={reload} /></div></div>;
  if (data.status === "completed") return <Navigate to={`/report/${id}`} replace />;
  return <Session interview={data} />;
}

function Session({ interview }) {
  const navigate = useNavigate();
  const { notify } = useUi();
  const questions = interview.questions;
  const [index, setIndex] = useState(() => Math.max(0, questions.findIndex((q) => !q.answer.text.trim())) || 0);
  const [answers, setAnswers] = useState(() => Object.fromEntries(questions.map((q) => [q.id, q.answer.text])));
  const [dirty, setDirty] = useState({});
  const [saveState, setSaveState] = useState("idle");
  const [elapsed, setElapsed] = useState(interview.elapsed_seconds);
  const [confirm, setConfirm] = useState(false);
  const [finishing, setFinishing] = useState(false);
  const [failure, setFailure] = useState("");
  const startedRef = useRef({ at: Date.now(), base: interview.elapsed_seconds });
  const latest = useRef({ answers, dirty, elapsed });
  latest.current = { answers, dirty, elapsed };

  useEffect(() => {
    const t = setInterval(() => setElapsed(startedRef.current.base + Math.floor((Date.now() - startedRef.current.at) / 1000)), 1000);
    return () => clearInterval(t);
  }, []);

  const current = questions[index];
  const save = useCallback(async (qid, quiet = false) => {
    const { answers: a, elapsed: e } = latest.current;
    if (!quiet) setSaveState("saving");
    try {
      await interviewApi.saveAnswer(interview.id, { question: qid, text: a[qid] ?? "", elapsed_seconds: e });
      setDirty((d) => { const n = { ...d }; delete n[qid]; return n; });
      setSaveState("saved");
      return true;
    } catch (err) { setSaveState("error"); notify(errorMessage(err, "Could not save your answer."), "error"); return false; }
  }, [interview.id, notify]);

  // Autosave 2.5 seconds after the user stops typing.
  const pending = useDebounced(JSON.stringify(dirty) + (answers[current.id] ?? ""), 2500);
  useEffect(() => { if (dirty[current.id]) save(current.id, true); }, [pending]); // eslint-disable-line react-hooks/exhaustive-deps

  const onChange = (value) => { setAnswers((a) => ({ ...a, [current.id]: value })); setDirty((d) => ({ ...d, [current.id]: true })); setSaveState("idle"); };
  const go = async (next) => { if (dirty[current.id]) await save(current.id, true); setIndex(next); setSaveState("idle"); };

  async function finish() {
    setFinishing(true); setFailure("");
    const ids = Object.keys(latest.current.dirty);
    for (const qid of ids) { if (!(await save(Number(qid), true))) { setFinishing(false); setConfirm(false); return; } }
    try {
      await interviewApi.complete(interview.id, { elapsed_seconds: latest.current.elapsed });
      navigate(`/report/${interview.id}`, { replace: true });
    } catch (err) { setFailure(errorMessage(err)); setFinishing(false); }
  }

  const answered = questions.filter((q) => (answers[q.id] || "").trim()).length;
  const remaining = interview.duration_minutes * 60 - elapsed;
  const over = remaining < 0;
  const text = answers[current.id] || "";
  const isLast = index === questions.length - 1;

  if (finishing && !failure) return (
    <div className="page"><div className="container-narrow card generating" role="status">
      <Spinner /><h2>Generating your report</h2><p className="muted">Scoring {answered} answers against the rubric. This usually takes a few seconds, longer if an AI provider is used.</p>
    </div></div>
  );

  return (
    <div className="page"><div className="session-shell">
      <div className="session-bar">
        <div><h1>{interview.job_title}</h1><p>{TYPE_LABELS[interview.interview_type]} interview, {cap(interview.difficulty)}. Question {index + 1} of {questions.length}.</p></div>
        <span className={`timer ${over ? "over" : ""}`} role="timer" aria-label={over ? "Over time" : "Time remaining"}><Clock size={17} />{over ? `+${formatTime(-remaining)} over` : formatTime(remaining)}</span>
      </div>
      <div className="stepper" role="group" aria-label="Question progress">
        {questions.map((q, i) => (
          <button key={q.id} type="button" onClick={() => go(i)} data-state={(answers[q.id] || "").trim() ? "answered" : "open"} aria-current={i === index ? "step" : undefined} aria-label={`Question ${i + 1}${(answers[q.id] || "").trim() ? ", answered" : ""}`} />
        ))}
      </div>
      <section className="room" aria-live="polite">
        <div className="q-meta"><span>Question {index + 1}</span><span>{TYPE_LABELS[current.category] || cap(current.category)}</span></div>
        <h2>{current.text}</h2>
        <p className="tip">{TIPS[current.category] || TIPS.general}</p>
      </section>
      <section className="card answer-card">
        <label htmlFor="answer" className="label">Your answer</label>
        <textarea id="answer" className="textarea" value={text} autoFocus onChange={(e) => onChange(e.target.value)} placeholder="Type your answer as you would say it in the interview."
          onKeyDown={(e) => { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") save(current.id); }} />
        <div className="answer-meta">
          <span>{wordCount(text)} words. {answered} of {questions.length} answered.</span>
          <span className={`save-state ${saveState === "saved" ? "ok" : ""}`}>
            {saveState === "saving" && <><Spinner /> Saving...</>}
            {saveState === "saved" && <><Check size={14} /> Saved to your account</>}
            {saveState === "error" && "Not saved. Check your connection."}
            {saveState === "idle" && (dirty[current.id] ? "Unsaved changes" : <><Save size={14} /> Autosaves as you type</>)}
          </span>
        </div>
        <div className="session-actions">
          <Button variant="secondary" type="button" disabled={index === 0} onClick={() => go(index - 1)}><ArrowLeft size={17} /> Previous</Button>
          <div className="row">
            <Button variant="secondary" type="button" onClick={() => save(current.id)} loading={saveState === "saving"}>Submit answer</Button>
            {isLast ? <Button type="button" onClick={() => setConfirm(true)}><Flag size={17} /> Finish interview</Button>
              : <Button type="button" onClick={() => go(index + 1)}>Next question <ArrowRight size={17} /></Button>}
          </div>
        </div>
        {!isLast && <button type="button" className="btn btn-ghost btn-sm" style={{ justifySelf: "end" }} onClick={() => setConfirm(true)}>Finish early</button>}
      </section>
      <p className="small muted row" style={{ gap: 8 }}><Info size={15} /> Ctrl + Enter saves your answer. You can leave and resume this interview from your dashboard.</p>
      {confirm && (
        <Modal title="Finish this interview?" onClose={() => !finishing && setConfirm(false)}
          actions={<><Button variant="secondary" onClick={() => setConfirm(false)} disabled={finishing}>Keep practising</Button><Button onClick={finish} loading={finishing}>Finish and get report</Button></>}>
          <p>You answered {answered} of {questions.length} questions. Unanswered questions score 0 and cannot be edited after you finish.</p>
          {failure && <div className="alert alert-error" role="alert">{failure}</div>}
        </Modal>
      )}
    </div></div>
  );
}
