import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { History as HistoryIcon, Search, Trash2 } from "lucide-react";
import { interviewApi } from "../services/endpoints";
import { errorMessage } from "../services/api";
import { useDebounced } from "../hooks/useAsync";
import { useUi } from "../context/UiContext";
import { Button, EmptyState, ErrorState, Modal, ScoreBadge, Skeleton } from "../components/ui";
import { TYPE_LABELS, TYPE_OPTIONS, cap, formatDate } from "../lib/format";

const PAGE = 10;

export default function History() {
  const { notify } = useUi();
  const [filters, setFilters] = useState({ q: "", interview_type: "", status: "", ordering: "newest" });
  const [page, setPage] = useState(1);
  const [state, setState] = useState({ data: null, loading: true, error: "" });
  const [target, setTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const q = useDebounced(filters.q, 300);

  const load = async () => {
    setState((s) => ({ ...s, loading: true, error: "" }));
    try { setState({ data: await interviewApi.list({ ...filters, q, page, page_size: PAGE }), loading: false, error: "" }); }
    catch (err) { setState({ data: null, loading: false, error: errorMessage(err) }); }
  };
  useEffect(() => { load(); }, [q, filters.interview_type, filters.status, filters.ordering, page]); // eslint-disable-line react-hooks/exhaustive-deps
  const update = (k) => (e) => { setFilters({ ...filters, [k]: e.target.value }); setPage(1); };

  async function remove() {
    setDeleting(true);
    try { await interviewApi.remove(target.id); notify("Interview deleted."); setTarget(null); if (state.data.results.length === 1 && page > 1) setPage(page - 1); else load(); }
    catch (err) { notify(errorMessage(err), "error"); } finally { setDeleting(false); }
  }

  const { data, loading, error } = state;
  const rows = data?.results || [];
  const pages = data ? Math.max(1, Math.ceil(data.count / PAGE)) : 1;
  const link = (i) => i.status === "completed" ? <Link className="btn btn-secondary btn-sm" to={`/report/${i.id}`}>View report</Link>
    : i.status === "in_progress" ? <Link className="btn btn-warm btn-sm" to={`/interview/${i.id}`}>Resume</Link> : null;

  return (
    <div className="page"><div className="container">
      <div className="page-head"><div><h1>Interview history</h1><p>Every practice session you have started. Only you can see these.</p></div><Link to="/interview/setup" className="btn btn-primary">New interview</Link></div>
      <div className="toolbar">
        <div className="search-box"><Search size={17} aria-hidden="true" /><input value={filters.q} onChange={update("q")} placeholder="Search by job title or company" aria-label="Search interviews" /></div>
        <select className="select" value={filters.interview_type} onChange={update("interview_type")} aria-label="Filter by category"><option value="">All categories</option>{TYPE_OPTIONS.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}</select>
        <select className="select" value={filters.status} onChange={update("status")} aria-label="Filter by status"><option value="">All statuses</option><option value="completed">Completed</option><option value="in_progress">In progress</option></select>
        <select className="select" value={filters.ordering} onChange={update("ordering")} aria-label="Sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="score">Highest score</option></select>
      </div>
      {error ? <ErrorState message={error} onRetry={load} /> : loading && !data ? <div className="card"><Skeleton height={240} /></div> : rows.length === 0 ? (
        <div className="card"><EmptyState icon={HistoryIcon} title={data.count === 0 && !filters.q && !filters.interview_type && !filters.status ? "No interviews yet" : "No interviews match your filters"} action={<Link to="/interview/setup" className="btn btn-primary">Start an interview</Link>}>Completed interviews appear here with their scores and reports.</EmptyState></div>
      ) : (
        <>
          <div className="card table-wrap" style={{ padding: 0, opacity: loading ? 0.6 : 1 }}>
            <table className="table">
              <thead><tr><th>Date</th><th>Job role</th><th>Category</th><th>Score</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr></thead>
              <tbody>{rows.map((i) => (
                <tr key={i.id}>
                  <td>{formatDate(i.completed_at || i.started_at)}</td>
                  <td><strong>{i.job_title}</strong>{i.company && <div className="small muted">{i.company}</div>}</td>
                  <td>{TYPE_LABELS[i.interview_type]}<div className="small muted">{cap(i.difficulty)}</div></td>
                  <td><span className="score-pill">{i.score ?? "-"}</span></td>
                  <td><ScoreBadge score={i.score} status={i.performance_status} /></td>
                  <td><div className="row" style={{ justifyContent: "flex-end" }}>{link(i)}<button className="icon-btn" aria-label={`Delete ${i.job_title} interview`} onClick={() => setTarget(i)}><Trash2 size={18} /></button></div></td>
                </tr>))}</tbody>
            </table>
          </div>
          <div className="cards-mobile">{rows.map((i) => (
            <div className="card history-card" key={i.id}>
              <div className="row spread"><strong>{i.job_title}</strong><span className="score-pill">{i.score ?? "-"}</span></div>
              <span className="small muted">{TYPE_LABELS[i.interview_type]}, {cap(i.difficulty)}, {formatDate(i.completed_at || i.started_at)}</span>
              <div className="row spread"><ScoreBadge score={i.score} status={i.performance_status} /><div className="row">{link(i)}<button className="icon-btn" aria-label="Delete interview" onClick={() => setTarget(i)}><Trash2 size={18} /></button></div></div>
            </div>))}</div>
          <div className="pagination"><span className="small muted">{data.count} interview{data.count === 1 ? "" : "s"}</span>
            <div className="row"><Button variant="secondary" size="sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button><span className="small">Page {page} of {pages}</span><Button variant="secondary" size="sm" disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</Button></div></div>
        </>
      )}
      {target && (
        <Modal title="Delete this interview?" onClose={() => setTarget(null)} actions={<><Button variant="secondary" onClick={() => setTarget(null)}>Cancel</Button><Button variant="danger" loading={deleting} onClick={remove}>Delete interview</Button></>}>
          <p>"{target.job_title}" and its answers, report and feedback will be permanently deleted. Your progress analytics will be recalculated.</p>
        </Modal>
      )}
    </div></div>
  );
}
