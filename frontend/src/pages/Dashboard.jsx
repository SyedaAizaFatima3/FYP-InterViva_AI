import { Link, useNavigate } from "react-router-dom";
import { Award, CheckCircle2, ChevronRight, Clock, Play, TrendingUp, Target, Sparkles, PlayCircle } from "lucide-react";
import { analyticsApi } from "../services/endpoints";
import { useAsync } from "../hooks/useAsync";
import { useAuth } from "../context/AuthContext";
import { EmptyState, ErrorState, Skeleton, StatCard, ScoreBadge, Meter } from "../components/ui";
import { SkillRadar, TrendChart } from "../components/Charts";
import { TYPE_LABELS, cap, formatDate } from "../lib/format";

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const { data, loading, error, reload } = useAsync(() => analyticsApi.dashboard(), []);
  const first = user.full_name.split(" ")[0];
  const start = (rec) => navigate("/interview/setup", { state: { interview_type: rec.interview_type, difficulty: rec.difficulty } });

  const header = (
    <div className="page-head">
      <div><h1>Welcome back, {first}</h1><p>Here is where your interview preparation stands.</p></div>
      <Link to="/interview/setup" className="btn btn-primary btn-lg"><Play size={18} /> Quick start interview</Link>
    </div>
  );
  if (error) return <div className="page"><div className="container">{header}<ErrorState message={error} onRetry={reload} /></div></div>;
  if (loading || !data) return (
    <div className="page"><div className="container">{header}
      <div className="grid-4">{[1, 2, 3, 4].map((i) => <div key={i} className="card"><Skeleton height={90} /></div>)}</div>
      <div className="split" style={{ marginTop: 20 }}><div className="card"><Skeleton height={280} /></div><div className="card"><Skeleton height={280} /></div></div>
    </div></div>
  );

  const { totals, recent, trend, skills, weaknesses, recommended, in_progress: resume } = data;
  const imp = totals.improvement;
  const radar = skills.map((s) => ({ skill: s.label.replace("Confidence & clarity", "Clarity").replace("Technical knowledge", "Technical").replace("Answer structure", "Structure"), score: s.average }));

  return (
    <div className="page"><div className="container">
      {header}
      {resume && (
        <div className="resume-banner">
          <span><strong>{resume.job_title}</strong> {TYPE_LABELS[resume.interview_type]} interview is still in progress.</span>
          <Link to={`/interview/${resume.id}`} className="btn btn-warm btn-sm"><PlayCircle size={16} /> Resume</Link>
        </div>
      )}
      <div className="grid-4">
        <StatCard icon={CheckCircle2} label="Interviews completed" value={totals.interviews_completed} note={totals.interviews_completed ? "Across all interview types" : "Complete one to see stats"} />
        <StatCard icon={Award} warm label="Average score" value={totals.average_score ?? "-"} note={totals.best_score != null ? `Best: ${totals.best_score}/100` : "No scored interviews yet"} />
        <StatCard icon={Clock} label="Practice time" value={totals.practice_hours >= 1 ? `${totals.practice_hours} h` : `${totals.practice_minutes} min`} note="Time spent in sessions" />
        <StatCard icon={TrendingUp} warm label="Improvement" value={imp.percent == null ? "-" : `${imp.percent > 0 ? "+" : ""}${imp.percent}%`}
          note={imp.points == null ? "Needs two completed interviews" : `${imp.points > 0 ? "+" : ""}${imp.points} points vs your first sessions`} />
      </div>

      <div className="split" style={{ marginTop: 20 }}>
        <section className="card">
          <div className="card-head"><div><h3>Performance over time</h3><p>Overall score of your last sessions</p></div><Link className="card-link" to="/progress">Full analytics</Link></div>
          {trend.length ? <TrendChart data={trend} /> : <div className="chart-empty">Your score chart appears after your first completed interview.</div>}
        </section>
        <section className="card">
          <div className="card-head"><div><h3>Skill assessment</h3><p>Average across sessions</p></div></div>
          {skills.length ? <SkillRadar data={radar} height={250} /> : <div className="chart-empty">Skills are measured from your first report.</div>}
        </section>
      </div>

      <div className="split" style={{ marginTop: 20 }}>
        <section className="card">
          <div className="card-head"><div><h3>Recent activity</h3></div><Link className="card-link" to="/history">View all</Link></div>
          {recent.length === 0 ? (
            <EmptyState icon={Target} title="No interviews yet" action={<Link to="/interview/setup" className="btn btn-primary">Start your first interview</Link>}>Your completed sessions will be listed here with their scores.</EmptyState>
          ) : (
            <div className="list">{recent.map((r) => (
              <Link key={r.id} to={`/report/${r.id}`} className="list-item" style={{ color: "inherit" }}>
                <div className="list-main"><strong>{r.job_title}</strong><span>{TYPE_LABELS[r.interview_type]}, {formatDate(r.completed_at)}</span></div>
                <span className="score-pill">{r.score}</span><ChevronRight size={18} color="var(--text-3)" />
              </Link>))}</div>
          )}
        </section>
        <section className="card">
          <div className="card-head"><div><h3>Needs improvement</h3><p>Skills averaging below 70</p></div></div>
          {weaknesses.length === 0 ? <p className="muted small">{skills.length ? "No weak areas right now. Try a harder difficulty." : "Weak areas are identified after your first report."}</p> :
            weaknesses.map((w) => (<div className="weak" key={w.skill}><Meter label={w.label} value={w.score} /><p>{w.tip}</p></div>))}
        </section>
      </div>

      <section className="card" style={{ marginTop: 20 }}>
        <div className="card-head"><div><h3>Recommended practice</h3><p>{skills.length ? "Picked from your weakest skills" : "A good way to begin"}</p></div></div>
        <div className="grid-3">{recommended.map((r) => (
          <div className="reco" key={r.title}>
            <div className="row"><Sparkles size={16} color="var(--accent)" /><strong>{r.title}</strong></div>
            <p>{r.reason}</p>
            <div className="row spread"><span className="badge">{TYPE_LABELS[r.interview_type]}, {cap(r.difficulty)}</span><button className="btn btn-secondary btn-sm" onClick={() => start(r)}>Start</button></div>
          </div>))}
        </div>
      </section>
    </div></div>
  );
}
