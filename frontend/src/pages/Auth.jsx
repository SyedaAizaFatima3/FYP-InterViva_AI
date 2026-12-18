import { useState } from "react";
import { Link, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { CheckCircle2, ShieldCheck, LineChart, Target, AlertCircle } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useUi } from "../context/UiContext";
import { authApi } from "../services/endpoints";
import { errorMessage, fieldErrors } from "../services/api";
import { Button, Field, PasswordInput, PasswordStrength } from "../components/ui";

function AuthShell({ title, sub, children, footer }) {
  return (
    <div className="auth">
      <aside className="auth-aside">
        <h2>practice the answers that matter.</h2>
        <p>Personalised questions, a transparent scoring rubric, and a record of how you improve.</p>
        <ul>
          <li><Target size={18} /> Questions matched to your role and level</li>
          <li><ShieldCheck size={18} /> Your answers stay private to your account</li>
          <li><LineChart size={18} /> Progress tracked across every session</li>
        </ul>
      </aside>
      <div className="auth-main">
        <div className="auth-card">
          <div><h1 style={{ fontSize: "2rem" }}>{title}</h1><p className="sub">{sub}</p></div>
          {children}
          {footer && <p className="auth-foot">{footer}</p>}
        </div>
      </div>
    </div>
  );
}

const Err = ({ children }) => children ? <div className="alert alert-error" role="alert"><AlertCircle size={18} /><span>{children}</span></div> : null;

export function Login() {
  const { login } = useAuth();
  const { notify } = useUi();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault();
    if (!form.email.trim() || !form.password) { setError("Enter your email and password."); return; }
    setBusy(true); setError("");
    try {
      const u = await login(form.email.trim(), form.password);
      notify(`Welcome back, ${u.full_name.split(" ")[0]}.`);
      navigate(location.state?.from || "/dashboard", { replace: true });
    } catch (err) { setError(errorMessage(err, "Could not sign in.")); } finally { setBusy(false); }
  }
  return (
    <AuthShell title="Log in" sub="Continue your interview practice." footer={<>New here? <Link to="/register">Create an account</Link></>}>
      <form className="stack" onSubmit={submit} noValidate>
        <Err>{error}</Err>
        <Field label="Email"><input className="input" type="email" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" /></Field>
        <Field label="Password"><PasswordInput value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /></Field>
        <div className="row spread"><span /><Link to="/forgot-password" className="small">Forgot password?</Link></div>
        <Button loading={busy} size="lg" className="btn-block">Log in</Button>
      </form>
    </AuthShell>
  );
}

export function Register() {
  const { register } = useAuth();
  const { notify } = useUi();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: "", email: "", password: "", confirm: "", target_role: "" });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  async function submit(e) {
    e.preventDefault();
    const local = {};
    if (form.full_name.trim().length < 2) local.full_name = "Enter your full name.";
    if (!/^\S+@\S+\.\S+$/.test(form.email)) local.email = "Enter a valid email address.";
    if (form.password.length < 8) local.password = "Use at least 8 characters.";
    if (form.password !== form.confirm) local.confirm = "Passwords do not match.";
    setErrors(local); setError("");
    if (Object.keys(local).length) return;
    setBusy(true);
    try {
      await register({ full_name: form.full_name.trim(), email: form.email.trim(), password: form.password, target_role: form.target_role.trim() });
      notify("Account created. Let's set up your first interview.");
      navigate("/dashboard", { replace: true });
    } catch (err) { setErrors(fieldErrors(err)); setError(errorMessage(err)); } finally { setBusy(false); }
  }
  return (
    <AuthShell title="Create your account" sub="Free to use. Takes under a minute." footer={<>Already registered? <Link to="/login">Log in</Link></>}>
      <form className="stack" onSubmit={submit} noValidate>
        <Err>{error}</Err>
        <Field label="Full name" error={errors.full_name}><input className="input" autoComplete="name" value={form.full_name} onChange={set("full_name")} /></Field>
        <Field label="Email" error={errors.email}><input className="input" type="email" autoComplete="email" value={form.email} onChange={set("email")} /></Field>
        <Field label="Target job role" hint="(optional)"><input className="input" value={form.target_role} onChange={set("target_role")} placeholder="e.g. Frontend Developer" /></Field>
        <Field label="Password" error={errors.password}><PasswordInput autoComplete="new-password" value={form.password} onChange={set("password")} /></Field>
        <PasswordStrength value={form.password} />
        <Field label="Confirm password" error={errors.confirm}><PasswordInput autoComplete="new-password" value={form.confirm} onChange={set("confirm")} /></Field>
        <Button loading={busy} size="lg" className="btn-block">Create account</Button>
      </form>
    </AuthShell>
  );
}

export function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(e) {
    e.preventDefault();
    if (!/^\S+@\S+\.\S+$/.test(email)) { setError("Enter a valid email address."); return; }
    setBusy(true); setError("");
    try { await authApi.requestReset(email.trim()); setDone(true); } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  }
  return (
    <AuthShell title="Reset your password" sub="Enter your account email and we will send a reset link." footer={<Link to="/login">Back to log in</Link>}>
      {done ? (
        <div className="alert alert-success" role="status"><CheckCircle2 size={18} /><span>If an account exists for {email}, a reset link is on its way. It expires in one hour. During local development the link is printed in the backend terminal.</span></div>
      ) : (
        <form className="stack" onSubmit={submit} noValidate>
          <Err>{error}</Err>
          <Field label="Email"><input className="input" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
          <Button loading={busy} size="lg" className="btn-block">Send reset link</Button>
        </form>
      )}
    </AuthShell>
  );
}

export function ResetPassword() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { notify } = useUi();
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const uid = params.get("uid"), token = params.get("token");
  async function submit(e) {
    e.preventDefault();
    if (password.length < 8) { setError("Use at least 8 characters."); return; }
    if (password !== confirm) { setError("Passwords do not match."); return; }
    setBusy(true); setError("");
    try { await authApi.confirmReset({ uid, token, password }); notify("Password updated. Please log in."); navigate("/login", { replace: true }); }
    catch (err) { setError(errorMessage(err)); } finally { setBusy(false); }
  }
  if (!uid || !token) return <AuthShell title="Link not valid" sub="This reset link is incomplete." footer={<Link to="/forgot-password">Request a new link</Link>}><span /></AuthShell>;
  return (
    <AuthShell title="Choose a new password" sub="Use at least 8 characters that you have not used elsewhere.">
      <form className="stack" onSubmit={submit} noValidate>
        <Err>{error}</Err>
        <Field label="New password"><PasswordInput autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
        <PasswordStrength value={password} />
        <Field label="Confirm new password"><PasswordInput autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} /></Field>
        <Button loading={busy} size="lg" className="btn-block">Update password</Button>
      </form>
    </AuthShell>
  );
}
