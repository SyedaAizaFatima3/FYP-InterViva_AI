import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { AlertTriangle, Bot, CheckCircle2, ChevronDown, ChevronUp, Cpu, Lightbulb, Printer, RotateCcw } from "lucide-react";
import { interviewApi } from "../services/endpoints";
import { useAsync } from "../hooks/useAsync";
import { ErrorState, Meter, PageLoading, ScoreRing } from "../components/ui";
import { SkillRadar } from "../components/Charts";
import { SKILL_LABELS, TYPE_LABELS, cap, formatDate, minutesLabel, scoreTone } from "../lib/format";

const DIMS = [["relevance_score", "Relevance"], ["technical_score", "Technical knowledge"], ["structure_score", "Answer structure"], ["communication_score", "Communication"], ["clarity_score", "Confidence & clarity"]];
const NOTES = {
  relevance_score: "Did the answer address the question?", technical_score: "Key concepts and specifics", structure_score: "Order, examples and closing",
  communication_score: "Sentence length, filler words, tone", clarity_score: "Direct, confident wording (from text only)",
};

export default function PerformanceReport() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data, loading, error, reload } = useAsync(() => interviewApi.report(id), [id]);
  const [open, setOpen] = useState(0);
  if (loading) return <PageLoading label="Loading your report..." />;
  if (error) return <div className="page"><div className="container"><ErrorState message={error} onRetry={reload} /></div></div>;
  const { interview, report, questions, answers_retained: retained } = data;
  const ai = report.source === "ai";
  const radar = DIMS.map(([k, label]) => ({ skill: label.replace("Confidence & clarity", "Clarity").replace("Technical knowledge", "Technical").replace("Answer structure", "Structure"), score: report[k] }));
  const practice = (rec) => navigate("/interview/setup", { state: { interview_type: rec.practice_category || interview.interview_type, difficulty: interview.difficulty } });

  return (
    <div className="page"><div className="container">
      <div className="page-head">
        <div><h1>Performance report</h1><p>{interview.job_title}, {TYPE_LABELS[interview.interview_type]} interview, {formatDate(interview.completed_at)}</p></div>
        <div className="row no-print">
          <button className="btn btn-secondary" onClick={() => window.print()}><Printer size={17} /> Print or save PDF</button>
          <Link to="/interview/setup" className="btn btn-primary"><RotateCcw size={17} /> practice again</Link>
        </div>
      </div>

      <div className={`source-banner ${ai ? "ai" : "rule"}`} role="note">
        {ai ? <Bot size={22} /> : <Cpu size={22} />}
        <div><strong>{report.source_label}</strong>
          <p>{ai ? `Scored by ${report.model_name || "an AI model"} using the InterViva rubric. AI feedback can be wrong; treat it as guidance.`
            : `${report.source_note} Scores come from measurable features of your text (concept coverage, structure, wording). It cannot confirm technical correctness.`}</p></div>
      </div>

      <section className="card report-hero">
        <ScoreRing value={report.overall_score} size={170} caption="out of 100" />
        <div>
          <span className={`badge badge-${scoreTone(report.overall_score)}`}>{interview.performance_status}</span>
          <p className="summary-text">{report.summary}</p>
          <div className="facts">
            <span><strong>{report.answered_count}/{report.total_questions}</strong>Questions answered</span>
            <span><strong>{minutesLabel(interview.elapsed_seconds)}</strong>Time spent</span>
            <span><strong>{cap(interview.difficulty)}</strong>Difficulty</span>
          </div>
        </div>
      </section>

      <div className="grid-2" style={{ marginTop: 20 }}>
        <section className="card">
          <div className="card-head"><div><h3>Score breakdown</h3><p>Each dimension is scored 0 to 100</p></div></div>
          <div className="stack" style={{ gap: 18 }}>{DIMS.map(([k, label]) => <Meter key={k} label={label} value={report[k]} note={NOTES[k]} />)}</div>
        </section>
        <section className="card">
          <div className="card-head"><div><h3>Skill shape</h3></div></div>
          <SkillRadar data={radar} />
        </section>
      </div>

      <div className="grid-3" style={{ marginTop: 20 }}>
        <section className="card insight good"><h3>Strengths</h3>{report.strengths.length ? <ul>{report.strengths.map((s) => <li key={s}><CheckCircle2 size={17} />{s}</li>)}</ul> : <p className="muted small">Answer more questions to reveal strengths.</p>}</section>
        <section className="card insight warn"><h3>Weaknesses</h3>{report.weaknesses.length ? <ul>{report.weaknesses.map((s) => <li key={s}><AlertTriangle size={17} />{s}</li>)}</ul> : <p className="muted small">No major weaknesses found.</p>}</section>
        <section className="card insight"><h3>Areas to improve</h3>{report.improvement_areas.length ? <ul>{report.improvement_areas.map((s) => <li key={s}><Lightbulb size={17} color="var(--warm-ink)" />{s}</li>)}</ul> : <p className="muted small">Keep practising at a higher difficulty.</p>}</section>
      </div>

      <section className="card" style={{ marginTop: 20 }}>
        <div className="card-head"><div><h3>Personalised recommendations</h3></div></div>
        {report.recommendations.map((r) => (
          <div className="rec" key={r.title}>
            <div><strong>{r.title}</strong><p>{r.detail}</p></div>
            <button className="btn btn-secondary btn-sm no-print" onClick={() => practice(r)}>practice this</button>
          </div>))}
      </section>

      <h2 style={{ margin: "36px 0 16px" }}>Question-by-question feedback</h2>
      {!retained && <div className="alert alert-info" style={{ marginBottom: 14 }}>Your privacy settings do not keep answer text after the report is generated, so answers are not shown below.</div>}
      {questions.map((q, i) => {
        const a = q.assessment;
        const isOpen = open === i;
        return (
          <article className="qf" key={q.id}>
            <button type="button" aria-expanded={isOpen} onClick={() => setOpen(isOpen ? -1 : i)}>
              <span className="qf-num">{q.order}</span><span className="qf-title">{q.text}</span>
              <span className={`badge badge-${scoreTone(a?.overall_score)}`}>{a ? a.overall_score : 0}/100</span>
              {isOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
            </button>
            {(isOpen || false) && a && (
              <div className="qf-body">
                <div style={{ paddingTop: 16 }}><span className="label">Your answer</span>
                  {q.answer_text ? <div className="qf-answer">{q.answer_text}</div> : <div className="qf-answer empty-answer">{q.word_count ? `Answer text not kept (${q.word_count} words).` : "No answer submitted."}</div>}</div>
                <div className="mini-scores">
                  {DIMS.map(([k, label]) => <div key={k}><strong>{a[k]}</strong><span>{label.replace("Confidence & clarity", "Clarity").replace("Technical knowledge", "Technical").replace("Answer structure", "Structure")}</span></div>)}
                </div>
                <p>{a.feedback}</p>
                <div className="two-col-lists">
                  <div><h4>What worked</h4>{a.strengths.length ? <ul>{a.strengths.map((s) => <li key={s}>{s}</li>)}</ul> : <p className="small muted">Nothing specific to highlight.</p>}</div>
                  <div><h4>What to improve</h4>{a.improvements.length ? <ul>{a.improvements.map((s) => <li key={s}>{s}</li>)}</ul> : <p className="small muted">No improvements flagged.</p>}</div>
                </div>
                {a.missing_concepts.length > 0 && <div><h4 style={{ marginBottom: 8 }}>Concepts to cover</h4><div className="chips">{a.missing_concepts.map((c) => <span className="chip" key={c}>{c}</span>)}</div></div>}
                <div><span className="improved-label">{a.improved_answer_type === "model_answer" ? "Improved version of your answer (AI-written)" : "Improved answer outline (a guide, not a model answer)"}</span><div className="improved">{a.improved_answer}</div></div>
              </div>
            )}
          </article>
        );
      })}
      <p className="small muted" style={{ marginTop: 24 }}>{SKILL_LABELS.clarity} is inferred from wording only. No audio or video was analysed.</p>
    </div></div>
  );
}
