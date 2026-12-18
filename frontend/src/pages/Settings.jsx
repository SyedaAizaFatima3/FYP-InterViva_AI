import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Bell, KeyRound, LogOut, Moon, Shield, User } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useUi } from "../context/UiContext";
import { authApi } from "../services/endpoints";
import { errorMessage, fieldErrors } from "../services/api";
import { Button, Field, Modal, PasswordInput, PasswordStrength, Toggle } from "../components/ui";

const SECTIONS = [["account", "Account", User], ["password", "Password", KeyRound], ["notifications", "Notifications", Bell], ["theme", "Theme", Moon], ["privacy", "Privacy", Shield]];

export default function Settings() {
  const { user, setUser, logout } = useAuth();
  const { notify, theme, setTheme } = useUi();
  const navigate = useNavigate();
  const [tab, setTab] = useState("account");
  const p = user.profile;

  async function patchProfile(patch, message = "Settings saved.") {
    try { setUser(await authApi.updateMe({ profile: patch })); notify(message); } catch (err) { notify(errorMessage(err), "error"); }
  }
  async function signOut() { await logout(); navigate("/"); }

  return (
    <div className="page"><div className="container">
      <div className="page-head"><div><h1>Settings</h1><p>Manage your account, notifications and privacy.</p></div></div>
      <div className="settings-layout">
        <nav className="settings-nav" aria-label="Settings sections">
          {SECTIONS.map(([k, label, Icon]) => <button key={k} aria-current={tab === k} onClick={() => setTab(k)}><Icon size={17} /> {label}</button>)}
          <button onClick={signOut}><LogOut size={17} /> Log out</button>
        </nav>
        <div>
          {tab === "account" && <AccountSection user={user} />}
          {tab === "password" && <PasswordSection />}
          {tab === "notifications" && (
            <section className="card"><div className="card-head"><div><h3>Notification preferences</h3><p>Choose what InterViva may email you.</p></div></div>
              {[["email_notifications", "Email notifications", "Report-ready alerts and account messages."], ["practice_reminders", "Practice reminders", "A nudge if you have not practiced for a while."], ["weekly_summary", "Weekly progress summary", "A short summary of your scores each week."]].map(([k, t, d]) => (
                <div className="setting-row" key={k}><div><strong>{t}</strong><p>{d}</p></div><Toggle label={t} checked={p[k]} onChange={(v) => patchProfile({ [k]: v })} /></div>))}
              <p className="small muted" style={{ marginTop: 12 }}>Preferences are saved now. Email delivery requires SMTP to be configured on the server.</p>
            </section>)}
          {tab === "theme" && (
            <section className="card"><div className="card-head"><div><h3>Theme</h3><p>Light, dark, or follow your device.</p></div></div>
              <div className="segmented" role="group" aria-label="Theme">{["light", "dark", "system"].map((t) => <button key={t} aria-pressed={theme === t} onClick={() => { setTheme(t); patchProfile({ theme: t }, "Theme saved."); }}>{t[0].toUpperCase() + t.slice(1)}</button>)}</div>
            </section>)}
          {tab === "privacy" && (
            <section className="card"><div className="card-head"><div><h3>Privacy</h3><p>You control how your answers are handled.</p></div></div>
              <div className="setting-row"><div><strong>Keep my answer text</strong><p>When off, the text of your answers is deleted as soon as your report is generated. Scores and feedback are kept.</p></div><Toggle label="Keep my answer text" checked={p.save_answer_text} onChange={(v) => patchProfile({ save_answer_text: v })} /></div>
              <div className="setting-row"><div><strong>Allow AI processing</strong><p>When off, your answers are never sent to an external AI provider. The rule-based evaluator is used instead.</p></div><Toggle label="Allow AI processing" checked={p.allow_ai_processing} onChange={(v) => patchProfile({ allow_ai_processing: v })} /></div>
            </section>)}
        </div>
      </div>
    </div></div>
  );
}

function PasswordSection() {
  const { notify } = useUi();
  const [f, setF] = useState({ current_password: "", new_password: "", confirm: "" });
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault();
    if (f.new_password !== f.confirm) { setErrors({ confirm: "Passwords do not match." }); return; }
    setBusy(true); setErrors({});
    try { await authApi.changePassword({ current_password: f.current_password, new_password: f.new_password }); setF({ current_password: "", new_password: "", confirm: "" }); notify("Password changed."); }
    catch (err) { setErrors(fieldErrors(err)); if (!Object.keys(fieldErrors(err)).length) notify(errorMessage(err), "error"); } finally { setBusy(false); }
  }
  return (
    <section className="card"><div className="card-head"><div><h3>Change password</h3></div></div>
      <form className="stack" onSubmit={submit} style={{ maxWidth: 420 }} noValidate>
        <Field label="Current password" error={errors.current_password}><PasswordInput value={f.current_password} onChange={(e) => setF({ ...f, current_password: e.target.value })} /></Field>
        <Field label="New password" error={errors.new_password || errors.non_field_errors}><PasswordInput autoComplete="new-password" value={f.new_password} onChange={(e) => setF({ ...f, new_password: e.target.value })} /></Field>
        <PasswordStrength value={f.new_password} />
        <Field label="Confirm new password" error={errors.confirm}><PasswordInput autoComplete="new-password" value={f.confirm} onChange={(e) => setF({ ...f, confirm: e.target.value })} /></Field>
        <div><Button loading={busy}>Update password</Button></div>
      </form>
    </section>
  );
}

function AccountSection({ user }) {
  const { logout } = useAuth();
  const { notify } = useUi();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function remove() {
    setBusy(true); setError("");
    try { await authApi.deleteAccount(password); await logout(); notify("Your account has been deleted."); navigate("/"); }
    catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  }
  return (
    <div className="stack" style={{ gap: 20 }}>
      <section className="card"><div className="card-head"><div><h3>Account</h3></div></div>
        <div className="setting-row"><div><strong>{user.full_name}</strong><p>{user.email}</p></div><a className="btn btn-secondary btn-sm" href="/profile">Edit profile</a></div>
      </section>
      <section className="card danger-zone"><div className="card-head"><div><h3>Delete account</h3><p>Permanently deletes your profile, interviews, answers and reports. This cannot be undone.</p></div></div>
        <Button variant="danger-soft" onClick={() => setOpen(true)}>Delete my account</Button></section>
      {open && (
        <Modal title="Delete your account?" onClose={() => setOpen(false)} actions={<><Button variant="secondary" onClick={() => setOpen(false)}>Cancel</Button><Button variant="danger" loading={busy} onClick={remove} disabled={!password}>Delete permanently</Button></>}>
          <p>Enter your password to confirm.</p>
          {error && <div className="alert alert-error" role="alert">{error}</div>}
          <Field label="Password"><PasswordInput value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
        </Modal>)}
    </div>
  );
}
