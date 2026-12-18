import { useCallback, useEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { Bell, CheckCheck, LogOut, Menu, Moon, Search, Settings, Sun, User, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useUi } from "../context/UiContext";
import { authApi, analyticsApi } from "../services/endpoints";
import { useDebounced } from "../hooks/useAsync";
import { Avatar, useClickAway } from "./ui";
import { formatDate } from "../lib/format";


export function Brand() {
  return (
    <>
      <style>{`
        .brand-mark {
          width: 44px;
          height: 44px;
          min-width: 44px;
          border-radius: 10px;
          overflow: hidden;
          display: flex;
          align-items: center;
          justify-content: center;
          background: transparent;
        }

        .brand-mark img {
          width: 100%;
          height: 100%;
          object-fit: contain;
          display: block;
        }
      `}</style>

      <Link to="/" className="brand" aria-label="InterViva AI home">
        <span className="brand-mark">
          <img src="/LOGO.png" alt="InterViva AI Logo" />
        </span>
        <span>InterViva <em>AI</em></span>
      </Link>
    </>
  );
}


const LINKS = [
  ["/", "Home", true], ["/dashboard", "Dashboard"], ["/interview/setup", "Practice Interview"], ["/history", "Interview History"],
  ["/progress", "Progress & Analytics"], ["/questions", "Question Bank"], ["/about", "About"],
];
const PAGES = [["Dashboard", "/dashboard"], ["Practice Interview", "/interview/setup"], ["Interview History", "/history"], ["Progress & Analytics", "/progress"],
  ["Question Bank", "/questions"], ["My Profile", "/profile"], ["Settings", "/settings"], ["About", "/about"]];

function SearchMenu({ onClose }) {
  const { user } = useAuth();
  const [q, setQ] = useState("");
  const [remote, setRemote] = useState({ questions: [], interviews: [] });
  const term = useDebounced(q.trim(), 250);
  const navigate = useNavigate();
  useEffect(() => {
    if (term.length < 2 || !user) { setRemote({ questions: [], interviews: [] }); return undefined; }
    let live = true;
    analyticsApi.search(term).then((r) => live && setRemote(r)).catch(() => {});
    return () => { live = false; };
  }, [term, user]);
  const pages = PAGES.filter(([n]) => n.toLowerCase().includes(q.trim().toLowerCase())).slice(0, 5);
  const go = (path) => { navigate(path); onClose(); };
  const none = q.trim().length >= 2 && !pages.length && !remote.questions.length && !remote.interviews.length;
  return (
    <div className="popover search-popover" role="dialog" aria-label="Search">
      <div className="search-box"><Search size={17} aria-hidden="true" />
        <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search pages, questions, interviews" aria-label="Search"
          onKeyDown={(e) => { if (e.key === "Enter") { if (pages[0]) go(pages[0][1]); else if (q.trim()) go(`/questions?q=${encodeURIComponent(q.trim())}`); } }} />
        {q && <button type="button" className="icon-btn" style={{ width: 28, height: 28 }} aria-label="Clear search" onClick={() => setQ("")}><X size={15} /></button>}
      </div>
      {pages.length > 0 && <div className="search-group"><h4>Pages</h4>{pages.map(([n, p]) => <button key={p} className="menu-item" onClick={() => go(p)}>{n}</button>)}</div>}
      {remote.interviews.length > 0 && <div className="search-group"><h4>Your interviews</h4>{remote.interviews.map((i) => (
        <button key={i.id} className="menu-item" style={{ display: "block" }} onClick={() => go(i.status === "completed" ? `/report/${i.id}` : `/interview/${i.id}`)}>{i.job_title}<small className="muted"> {i.interview_type}{i.score != null ? `, ${i.score}/100` : ""}</small></button>))}</div>}
      {remote.questions.length > 0 && <div className="search-group"><h4>Question bank</h4>{remote.questions.map((x) => (
        <button key={x.id} className="menu-item" onClick={() => go(`/questions?q=${encodeURIComponent(term)}`)}>{x.text.length > 70 ? `${x.text.slice(0, 70)}...` : x.text}</button>))}</div>}
      {none && <p className="small muted" style={{ padding: 12 }}>No results for "{q}".</p>}
      {!user && q.trim().length >= 2 && <p className="small muted" style={{ padding: "8px 10px" }}>Sign in to search your interviews.</p>}
    </div>
  );
}

function Notifications() {
  const [items, setItems] = useState([]);
  const navigate = useNavigate();
  const load = useCallback(() => authApi.notifications().then(setItems).catch(() => {}), []);
  useEffect(() => { load(); }, [load]);
  const unread = items.some((n) => !n.read);
  const open = async (n) => { if (!n.read) { await authApi.readNotification(n.id).catch(() => {}); load(); } if (n.link) navigate(n.link); };
  return (
    <div className="popover" role="dialog" aria-label="Notifications" style={{ width: 340 }}>
      <div className="popover-title"><span>Notifications</span>
        {unread && <button className="btn btn-ghost btn-sm" onClick={async () => { await authApi.readAllNotifications(); load(); }}><CheckCheck size={14} /> Mark all read</button>}
      </div>
      {items.length === 0 && <p className="small muted" style={{ padding: 12 }}>You are all caught up.</p>}
      <div style={{ maxHeight: 340, overflowY: "auto" }}>
        {items.map((n) => (
          <button key={n.id} className={`notice-item ${n.read ? "" : "unread"}`} onClick={() => open(n)}>
            <strong>{n.title}</strong>{n.body && <span>{n.body}</span>}<small>{formatDate(n.created_at)}</small>
          </button>))}
      </div>
    </div>
  );
}

function Popover({ icon: Icon, label, badge, children, refreshKey }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const close = useCallback(() => setOpen(false), []);
  useClickAway(ref, close);
  useEffect(() => { setOpen(false); }, [refreshKey]);
  return (
    <div className="popover-anchor" ref={ref}>
      <button className="icon-btn" aria-label={label} aria-expanded={open} aria-haspopup="dialog" onClick={() => setOpen((o) => !o)}><Icon size={20} />{badge && <span className="dot" />}</button>
      {open && children(close)}
    </div>
  );
}

export default function TopNav() {
  const { user, logout } = useAuth();
  const { resolvedTheme, toggleTheme, notify } = useUi();
  const [mobile, setMobile] = useState(false);
  const [unread, setUnread] = useState(false);
  const [menu, setMenu] = useState(false);
  const menuRef = useRef(null);
  const location = useLocation();
  const navigate = useNavigate();
  useClickAway(menuRef, useCallback(() => setMenu(false), []));
  useEffect(() => { setMobile(false); setMenu(false); }, [location.pathname]);
  useEffect(() => { if (user) authApi.notifications().then((n) => setUnread(n.some((x) => !x.read))).catch(() => {}); else setUnread(false); }, [user, location.pathname]);

  const signOut = async () => { await logout(); notify("You have been signed out."); navigate("/"); };
  const linkClass = ({ isActive }) => `nav-link ${isActive ? "active" : ""}`;
  const items = LINKS.map(([to, label, end]) => <NavLink key={to} to={to} end={end || to === "/interview/setup"} className={linkClass}>{label}</NavLink>);

  return (
    <header className="topnav">
      <div className="container topnav-inner">
        <Brand />
        <nav className="nav-links" aria-label="Main">{items}</nav>
        <div className="nav-actions">
          <Popover icon={Search} label="Search" refreshKey={location.pathname}>{(close) => <SearchMenu onClose={close} />}</Popover>
          {user && <Popover icon={Bell} label="Notifications" badge={unread} refreshKey={location.pathname}>{() => <Notifications />}</Popover>}
          <button className="icon-btn" onClick={toggleTheme} aria-label={resolvedTheme === "dark" ? "Switch to light mode" : "Switch to dark mode"}>
            {resolvedTheme === "dark" ? <Sun size={20} /> : <Moon size={20} />}
          </button>
          {user ? (
            <div className="popover-anchor" ref={menuRef}>
              <button className="icon-btn" style={{ width: 44 }} aria-label="Account menu" aria-expanded={menu} aria-haspopup="menu" onClick={() => setMenu((m) => !m)}><Avatar user={user} /></button>
              {menu && (
                <div className="popover" role="menu">
                  <div className="menu-head"><strong>{user.full_name}</strong><span>{user.email}</span></div>
                  <div className="menu-sep" />
                  <Link className="menu-item" role="menuitem" to="/profile"><User size={17} /> My profile</Link>
                  <Link className="menu-item" role="menuitem" to="/settings"><Settings size={17} /> Settings</Link>
                  <div className="menu-sep" />
                  <button className="menu-item" role="menuitem" onClick={signOut}><LogOut size={17} /> Log out</button>
                </div>)}
            </div>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost btn-sm hide-sm">Log in</Link>
              <Link to="/register" className="btn btn-primary btn-sm hide-sm">Register</Link>
            </>
          )}
          <button className="icon-btn mobile-toggle" aria-label={mobile ? "Close menu" : "Open menu"} aria-expanded={mobile} onClick={() => setMobile((m) => !m)}>{mobile ? <X size={22} /> : <Menu size={22} />}</button>
        </div>
      </div>
      {mobile && (
        <nav className="mobile-panel" aria-label="Mobile">
          {items}
          {!user && <div className="row" style={{ marginTop: 10 }}><Link to="/login" className="btn btn-secondary" style={{ flex: 1 }}>Log in</Link><Link to="/register" className="btn btn-primary" style={{ flex: 1 }}>Register</Link></div>}
        </nav>
      )}
    </header>
  );
}
