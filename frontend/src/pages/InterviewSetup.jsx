import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { Play, Clock, ListChecks } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useUi } from "../context/UiContext";
import { interviewApi } from "../services/endpoints";
import { errorMessage, fieldErrors } from "../services/api";
import { Button, ChipInput, Field } from "../components/ui";
import { LEVELS, TYPE_OPTIONS, TYPE_LABELS, cap } from "../lib/format";

const ROLES = ["Frontend Developer", "Backend Developer", "Full-Stack Developer", "Software Engineer", "Data Analyst", "React Developer", "Django Developer", "QA Engineer", "Project Manager"];
const INDUSTRIES = ["Information Technology", "Finance", "Healthcare", "Education", "Retail & E-commerce", "Other"];

export default function InterviewSetup() {
  const { user } = useAuth();
  const { notify } = useUi();
  const navigate = useNavigate();
  const preset = useLocation().state || {};
  const p = user.profile;
  const [f, setF] = useState({
    job_title: p.target_role || "", company: "", industry: p.industry || "Information Technology", experience_level: p.experience_level || "beginner",
    education: [p.education, p.field_of_study].filter(Boolean).join(", "), skills: p.skills || "", job_description: "",
    interview_type: preset.interview_type || "technical", difficulty: preset.difficulty || p.experience_level || "beginner", question_count: 5, duration_minutes: 15,
  });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    if (f.job_title.trim().length < 2) { setErrors({ job_title: "Enter the job title you are preparing for." }); return; }
    setBusy(true); setErrors({}); setError("");
    try {
      const iv = await interviewApi.create({ ...f, job_title: f.job_title.trim(), question_count: Number(f.question_count), duration_minutes: Number(f.duration_minutes) });
      notify(`Interview ready: ${iv.questions.length} questions.`);
      navigate(`/interview/${iv.id}`);
    } catch (err) { setErrors(fieldErrors(err)); setError(errorMessage(err)); } finally { setBusy(false); }
  }

  return (
    <div className="page"><div className="container">
      <div className="page-head"><div><h1>Practice interview</h1><p>Tell us about the role. Questions are chosen from your settings and profile.</p></div></div>
      <form onSubmit={submit} noValidate>
        <div className="split">
          <div className="card">
            {error && <div className="alert alert-error" role="alert" style={{ marginBottom: 20 }}>{error}</div>}
            <section className="form-section">
              <header><h3>The role</h3><p>Who are you preparing to be interviewed as?</p></header>
              <div className="form-grid">
                <Field label="Job title" error={errors.job_title}><input className="input" list="roles" value={f.job_title} onChange={set("job_title")} placeholder="e.g. Frontend Developer" /></Field>
                <datalist id="roles">{ROLES.map((r) => <option key={r} value={r} />)}</datalist>
                <Field label="Company" hint="(optional)"><input className="input" value={f.company} onChange={set("company")} placeholder="e.g. Acme Labs" /></Field>
                <Field label="Industry"><select className="select" value={f.industry} onChange={set("industry")}>{INDUSTRIES.map((i) => <option key={i}>{i}</option>)}</select></Field>
                <Field label="Experience level"><select className="select" value={f.experience_level} onChange={set("experience_level")}>{LEVELS.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}</select></Field>
                <Field label="Education" error={errors.education}><input className="input" value={f.education} onChange={set("education")} placeholder="e.g. BS Computer Science" /></Field>
                <Field label="Technical skills" hint="Press Enter after each"><ChipInput value={f.skills} onChange={(v) => setF({ ...f, skills: v })} placeholder="React, Django, SQL" /></Field>
                <Field className="full" label="Job description" hint="(optional) Paste it so questions can mention what the employer asks for"><textarea className="textarea" rows={3} value={f.job_description} onChange={set("job_description")} /></Field>
              </div>
            </section>
            <section className="form-section">
              <header><h3>Interview type</h3></header>
              <div className="type-grid">{TYPE_OPTIONS.map((t) => (
                <button type="button" key={t.value} className="type-card" aria-pressed={f.interview_type === t.value} onClick={() => setF({ ...f, interview_type: t.value })}><strong>{t.label}</strong><span>{t.hint}</span></button>))}
              </div>
            </section>
            <section className="form-section">
              <header><h3>Session settings</h3></header>
              <div className="form-grid">
                <Field label="Difficulty"><select className="select" value={f.difficulty} onChange={set("difficulty")}>{LEVELS.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}</select></Field>
                <Field label="Number of questions"><select className="select" value={f.question_count} onChange={set("question_count")}>{[3, 5, 8, 10, 15, 20].map((n) => <option key={n} value={n}>{n} questions</option>)}</select></Field>
                <Field label="Duration"><select className="select" value={f.duration_minutes} onChange={set("duration_minutes")}>{[10, 15, 20, 30, 45, 60].map((n) => <option key={n} value={n}>{n} minutes</option>)}</select></Field>
              </div>
            </section>
          </div>
          <aside className="card summary">
            <h3>Session summary</h3>
            <dl>
              <div><dt>Role</dt><dd>{f.job_title || "Not set"}</dd></div>
              <div><dt>Type</dt><dd>{TYPE_LABELS[f.interview_type]}</dd></div>
              <div><dt>Difficulty</dt><dd>{cap(f.difficulty)}</dd></div>
              <div><dt><ListChecks size={14} style={{ display: "inline" }} /> Questions</dt><dd>{f.question_count}</dd></div>
              <div><dt><Clock size={14} style={{ display: "inline" }} /> Time</dt><dd>{f.duration_minutes} min</dd></div>
            </dl>
            <Button loading={busy} size="lg" className="btn-block"><Play size={18} /> {busy ? "Preparing questions..." : "Start interview"}</Button>
            <p className="small muted">Your answers are saved to your account as you go, so you can leave and resume.</p>
          </aside>
        </div>
      </form>
    </div></div>
  );
}
