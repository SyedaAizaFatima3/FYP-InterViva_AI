import { cloneElement, isValidElement, useEffect, useId, useRef, useState } from "react";
import { Eye, EyeOff, X, AlertCircle } from "lucide-react";
import { scoreTone } from "../lib/format";

export function Spinner() { return <span className="spinner" aria-hidden="true" />; }

export function PageLoading({ label = "Loading..." }) {
  return <div className="page-loading" role="status"><div className="stack" style={{ justifyItems: "center" }}><Spinner /><span>{label}</span></div></div>;
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="card empty" role="alert">
      <div className="empty-icon" style={{ background: "var(--danger-soft)", color: "var(--danger)" }}><AlertCircle size={24} /></div>
      <h3>We could not load this page</h3>
      <p>{message}</p>
      {onRetry && <button type="button" className="btn btn-secondary" onClick={onRetry}>Try again</button>}
    </div>
  );
}

export function EmptyState({ icon: Icon, title, children, action }) {
  return (
    <div className="empty">
      {Icon && <div className="empty-icon"><Icon size={24} /></div>}
      <h3>{title}</h3>
      {children && <p>{children}</p>}
      {action}
    </div>
  );
}

export function Skeleton({ height = 20, width = "100%" }) { return <div className="skeleton" style={{ height, width }} aria-hidden="true" />; }

export function Button({ loading, children, variant = "primary", size, className = "", ...props }) {
  return (
    <button className={`btn btn-${variant} ${size ? `btn-${size}` : ""} ${className}`} disabled={loading || props.disabled} {...props}>
      {loading && <Spinner />}{children}
    </button>
  );
}

export function Field({ label, hint, error, children, className = "" }) {
  const id = useId();
  const child = isValidElement(children)
    ? cloneElement(children, { id, "aria-invalid": error ? "true" : undefined, "aria-describedby": error ? `${id}-e` : undefined })
    : children;
  return (
    <div className={`field ${className}`}>
      <label htmlFor={id}>{label}{hint && <span className="hint"> {hint}</span>}</label>
      {child}
      {error && <span id={`${id}-e`} className="error-text" role="alert">{error}</span>}
    </div>
  );
}

export function PasswordInput({ value, onChange, autoComplete = "current-password", placeholder, ...rest }) {
  const [show, setShow] = useState(false);
  return (
    <div className="password-wrap">
      <input className="input" type={show ? "text" : "password"} value={value} onChange={onChange} autoComplete={autoComplete} placeholder={placeholder} {...rest} />
      <button type="button" className="icon-btn" style={{ width: 36, height: 36 }} aria-label={show ? "Hide password" : "Show password"} onClick={() => setShow((s) => !s)}>
        {show ? <EyeOff size={18} /> : <Eye size={18} />}
      </button>
    </div>
  );
}

export function PasswordStrength({ value }) {
  const score = [value.length >= 8, /[A-Z]/.test(value) && /[a-z]/.test(value), /\d/.test(value), /[^A-Za-z0-9]/.test(value) || value.length >= 12].filter(Boolean).length;
  const labels = ["Too short", "Weak", "Fair", "Good", "Strong"];
  return (
    <div aria-live="polite">
      <div className="pw-meter" aria-hidden="true">{[1, 2, 3, 4].map((i) => <i key={i} className={i <= score ? "on" : ""} />)}</div>
      {value && <span className="hint small muted">Password strength: {labels[score]}</span>}
    </div>
  );
}

export function Modal({ title, children, onClose, actions }) {
  const ref = useRef(null);
  useEffect(() => {
    const prev = document.activeElement;
    ref.current?.focus();
    const onKey = (e) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("keydown", onKey); prev?.focus?.(); };
  }, [onClose]);
  return (
    <div className="modal-backdrop" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true" aria-label={title} tabIndex={-1} ref={ref}>
        <div className="row spread"><h3>{title}</h3><button className="icon-btn" aria-label="Close" onClick={onClose}><X size={18} /></button></div>
        <div className="stack">{children}</div>
        {actions && <div className="modal-actions">{actions}</div>}
      </div>
    </div>
  );
}


export function ScoreRing({ value, size = 160, stroke = 12, caption }) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;

  const tone = scoreTone(value);

  const color = {
    excellent: "var(--success)",
    good: "var(--teal)",
    fair: "var(--beige)",
    low: "var(--danger)",
    neutral: "var(--border-strong)",
  }[tone];

  return (
    <div
      className="ring"
      style={{ width: size, height: size }}
      role="img"
      aria-label={`Score ${value ?? 0} out of 100`}
    >
      <svg width={size} height={size}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke="var(--surface-3)"
          strokeWidth={stroke}
        />

        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={c}
          strokeDashoffset={c * (1 - (value || 0) / 100)}
          style={{ transition: "stroke-dashoffset .8s ease" }}
        />
      </svg>

      <div className="ring-label">
        <div
          className="ring-value"
          style={{ fontSize: size * 0.28 }}
        >
          {value != null ? `${value}%` : "-"}
        </div>

        {caption && (
          <div className="ring-caption">
            {caption}
          </div>
        )}
      </div>
    </div>
  );
}

export function Meter({ label, value, note }) {
  return (
    <div className="meter-row">
      <div className="top"><span>{label}</span><strong>{value}/100</strong></div>
      <div className="bar" role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={label}><span style={{ width: `${value}%` }} /></div>
      {note && <span className="small muted">{note}</span>}
    </div>
  );
}

export function StatCard({ icon: Icon, label, value, note, warm }) {
  return (
    <div className="card stat">
      <div className="stat-top"><span>{label}</span><span className={`stat-icon ${warm ? "warm" : ""}`}><Icon size={18} /></span></div>
      <div className="stat-value">{value}</div>
      <div className="stat-note">{note}</div>
    </div>
  );
}

export function ScoreBadge({ score, status }) {
  if (score == null) return <span className="badge">{status || "No score"}</span>;
  return <span className={`badge badge-${scoreTone(score)}`}>{status}</span>;
}

export function ChipInput({ value, onChange, placeholder }) {
  const [draft, setDraft] = useState("");
  const items = value.split(",").map((s) => s.trim()).filter(Boolean);
  const commit = (list) => onChange(list.join(", "));
  const add = () => {
    const parts = draft.split(",").map((s) => s.trim()).filter(Boolean);
    if (parts.length) commit([...new Set([...items, ...parts])].slice(0, 20));
    setDraft("");
  };
  return (
    <div className="chip-input">
      {items.map((s) => (
        <span className="chip" key={s}>{s}<button type="button" aria-label={`Remove ${s}`} onClick={() => commit(items.filter((x) => x !== s))}><X size={12} /></button></span>
      ))}
      <input value={draft} placeholder={items.length ? "" : placeholder} aria-label="Add a skill"
        onChange={(e) => setDraft(e.target.value)} onBlur={add}
        onKeyDown={(e) => { if (e.key === "Enter" || e.key === ",") { e.preventDefault(); add(); } else if (e.key === "Backspace" && !draft && items.length) commit(items.slice(0, -1)); }} />
    </div>
  );
}

export function Toggle({ checked, onChange, label }) {
  return <span className="switch"><input type="checkbox" role="switch" checked={checked} onChange={(e) => onChange(e.target.checked)} aria-label={label} /></span>;
}

export function useClickAway(ref, handler) {
  useEffect(() => {
    const onDown = (e) => { if (ref.current && !ref.current.contains(e.target)) handler(); };
    const onKey = (e) => { if (e.key === "Escape") handler(); };
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("mousedown", onDown); document.removeEventListener("keydown", onKey); };
  }, [ref, handler]);
}

export function Avatar({ user, large }) {
  const url = user?.profile?.avatar_url;
  const initial = (user?.full_name || user?.email || "U").charAt(0).toUpperCase();
  return <span className={`avatar ${large ? "avatar-lg" : ""}`}>{url ? <img src={url} alt="" /> : initial}</span>;
}
