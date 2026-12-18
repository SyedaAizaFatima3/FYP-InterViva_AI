import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { BookOpen, ChevronDown, Search } from "lucide-react";
import { questionApi } from "../services/endpoints";
import { errorMessage } from "../services/api";
import { useAsync, useDebounced } from "../hooks/useAsync";
import { Button, EmptyState, ErrorState, Skeleton } from "../components/ui";
import { cap } from "../lib/format";

const PAGE = 12;

export default function QuestionBank() {
  const [params] = useSearchParams();
  const [f, setF] = useState({ q: params.get("q") || "", category: "", difficulty: "", job_role: "", industry: "" });
  const [page, setPage] = useState(1);
  const [state, setState] = useState({ data: null, loading: true, error: "" });
  const [open, setOpen] = useState(null);
  const filters = useAsync(() => questionApi.filters(), []);
  const q = useDebounced(f.q, 300);

  const load = async () => {
    setState((s) => ({ ...s, loading: true, error: "" }));
    try { setState({ data: await questionApi.list({ ...f, q, page, page_size: PAGE }), loading: false, error: "" }); }
    catch (err) { setState({ data: null, loading: false, error: errorMessage(err) }); }
  };
  useEffect(() => { load(); }, [q, f.category, f.difficulty, f.job_role, f.industry, page]); // eslint-disable-line react-hooks/exhaustive-deps
  const set = (k) => (e) => { setF({ ...f, [k]: e.target.value }); setPage(1); };
  const fl = filters.data;
  const { data, loading, error } = state;
  const pages = data ? Math.max(1, Math.ceil(data.count / PAGE)) : 1;
  const anyFilter = Object.values(f).some(Boolean);

  return (
    <div className="page"><div className="container">
      <div className="page-head"><div><h1>Question bank</h1><p>{fl ? `${fl.total} questions` : "Questions"} across technical, HR, behavioral, coding and industry topics.</p></div></div>
      <div className="toolbar">
        <div className="search-box"><Search size={17} aria-hidden="true" /><input value={f.q} onChange={set("q")} placeholder="Search questions" aria-label="Search questions" /></div>
        <select className="select" value={f.category} onChange={set("category")} aria-label="Category"><option value="">All categories</option>{fl?.categories.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}</select>
        <select className="select" value={f.difficulty} onChange={set("difficulty")} aria-label="Difficulty"><option value="">All difficulties</option>{fl?.difficulties.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}</select>
        <select className="select" value={f.job_role} onChange={set("job_role")} aria-label="Job role"><option value="">All job roles</option>{fl?.job_roles.map((r) => <option key={r}>{r}</option>)}</select>
        <select className="select" value={f.industry} onChange={set("industry")} aria-label="Industry"><option value="">All industries</option>{fl?.industries.map((r) => <option key={r}>{r}</option>)}</select>
        {anyFilter && <Button variant="ghost" size="sm" onClick={() => { setF({ q: "", category: "", difficulty: "", job_role: "", industry: "" }); setPage(1); }}>Clear filters</Button>}
      </div>
      {error ? <ErrorState message={error} onRetry={load} /> : loading && !data ? <div className="qb-list">{[1, 2, 3, 4].map((i) => <div className="card" key={i}><Skeleton height={60} /></div>)}</div> :
        data.results.length === 0 ? <div className="card"><EmptyState icon={BookOpen} title="No questions found">Try a different search or clear the filters.</EmptyState></div> : (
          <>
            <div className="qb-list" style={{ opacity: loading ? 0.6 : 1 }}>{data.results.map((x) => (
              <article className="card qb" key={x.id}>
                <div className="qb-top"><span className="badge badge-good">{x.category_label}</span><span className="badge">{cap(x.difficulty)}</span><span className="badge">{x.job_role}</span>{x.industry !== "Information Technology" && <span className="badge badge-rule">{x.industry}</span>}</div>
                <h3>{x.text}</h3>
                {x.key_points.length > 0 && (open === x.id ? (<><ul>{x.key_points.map((p) => <li key={p}>{p}</li>)}</ul><button className="link" onClick={() => setOpen(null)}>Hide guidance</button></>)
                  : <button className="link" onClick={() => setOpen(x.id)}>What a strong answer covers <ChevronDown size={14} style={{ display: "inline" }} /></button>)}
              </article>))}</div>
            <div className="pagination"><span className="small muted">{data.count} questions</span>
              <div className="row"><Button variant="secondary" size="sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button><span className="small">Page {page} of {pages}</span><Button variant="secondary" size="sm" disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</Button></div></div>
            <p className="muted" style={{ marginTop: 28 }}>Ready to practice? <Link to="/interview/setup">Set up an interview</Link> and get a scored report.</p>
          </>)}
    </div></div>
  );
}
