import { useRef, useState } from "react";
import { Camera } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useUi } from "../context/UiContext";
import { authApi } from "../services/endpoints";
import { errorMessage, fieldErrors } from "../services/api";
import { Avatar, Button, ChipInput, Field } from "../components/ui";
import { LEVELS } from "../lib/format";

export default function Profile() {
  const { user, setUser } = useAuth();
  const { notify } = useUi();
  const p = user.profile;
  const [f, setF] = useState({
    full_name: user.full_name, email: user.email, education: p.education, university: p.university, field_of_study: p.field_of_study, skills: p.skills,
    experience_level: p.experience_level, work_experience: p.work_experience, target_role: p.target_role, industry: p.industry, career_goals: p.career_goals, location: p.location,
  });
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef(null);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function save(e) {
    e.preventDefault();
    const { full_name, email, ...profile } = f;
    const local = {};
    if (full_name.trim().length < 2) local.full_name = "Enter your full name.";
    if (!/^\S+@\S+\.\S+$/.test(email)) local.email = "Enter a valid email address.";
    setErrors(local);
    if (Object.keys(local).length) return;
    setBusy(true);
    try { setUser(await authApi.updateMe({ full_name, email, profile })); notify("Profile saved."); }
    catch (err) { setErrors(fieldErrors(err)); notify(errorMessage(err), "error"); } finally { setBusy(false); }
  }

  async function upload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 2 * 1024 * 1024) { notify("Choose an image under 2 MB.", "error"); return; }
    setUploading(true);
    const fd = new FormData();
    fd.append("profile.avatar", file);
    try { setUser(await authApi.updateMeForm(fd)); notify("Profile picture updated."); }
    catch (err) { notify(errorMessage(err), "error"); } finally { setUploading(false); e.target.value = ""; }
  }

  const err = (k) => errors[k] || errors[`profile.${k}`];
  return (
    <div className="page"><div className="container-narrow">
      <div className="page-head"><div><h1>My profile</h1><p>This information personalises the questions you get.</p></div></div>
      <form className="stack" onSubmit={save} noValidate style={{ gap: 20 }}>
        <section className="card">
          <div className="avatar-row">
            <Avatar user={user} large />
            <div className="stack" style={{ gap: 6 }}>
              <strong>{user.full_name}</strong>
              <input ref={fileRef} type="file" accept="image/png,image/jpeg,image/webp" hidden onChange={upload} aria-label="Upload profile picture" />
              <Button type="button" variant="secondary" size="sm" loading={uploading} onClick={() => fileRef.current?.click()}><Camera size={16} /> Change picture</Button>
              <span className="small muted">JPG, PNG or WebP, up to 2 MB.</span>
            </div>
          </div>
        </section>
        <section className="card"><div className="card-head"><h3>Personal details</h3></div>
          <div className="form-grid">
            <Field label="Full name" error={err("full_name")}><input className="input" value={f.full_name} onChange={set("full_name")} autoComplete="name" /></Field>
            <Field label="Email" error={err("email")}><input className="input" type="email" value={f.email} onChange={set("email")} autoComplete="email" /></Field>
            <Field label="Location"><input className="input" value={f.location} onChange={set("location")} placeholder="City, country" /></Field>
          </div></section>
        <section className="card"><div className="card-head"><h3>Education and skills</h3></div>
          <div className="form-grid">
            <Field label="Education"><input className="input" value={f.education} onChange={set("education")} placeholder="e.g. BS Software Engineering" /></Field>
            <Field label="University"><input className="input" value={f.university} onChange={set("university")} /></Field>
            <Field label="Field of study"><input className="input" value={f.field_of_study} onChange={set("field_of_study")} /></Field>
            <Field label="Experience level"><select className="select" value={f.experience_level} onChange={set("experience_level")}>{LEVELS.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}</select></Field>
            <Field className="full" label="Skills" hint="Press Enter after each"><ChipInput value={f.skills} onChange={(v) => setF({ ...f, skills: v })} placeholder="Python, React, SQL" /></Field>
            <Field className="full" label="Work experience"><textarea className="textarea" rows={3} value={f.work_experience} onChange={set("work_experience")} placeholder="Internships, projects or jobs" /></Field>
          </div></section>
        <section className="card"><div className="card-head"><h3>Career goals</h3></div>
          <div className="form-grid">
            <Field label="Target job role"><input className="input" value={f.target_role} onChange={set("target_role")} placeholder="e.g. Backend Developer" /></Field>
            <Field label="Industry"><input className="input" value={f.industry} onChange={set("industry")} /></Field>
            <Field className="full" label="Career goals"><textarea className="textarea" rows={3} value={f.career_goals} onChange={set("career_goals")} /></Field>
          </div></section>
        <div className="row" style={{ justifyContent: "flex-end" }}><Button size="lg" loading={busy}>Save profile</Button></div>
      </form>
    </div></div>
  );
}
