import { useState } from "react";
import { Link } from "react-router-dom";
import { BarChart3 } from "lucide-react";
import { analyticsApi } from "../services/endpoints";
import { useAsync } from "../hooks/useAsync";
import { EmptyState, ErrorState, Meter, PageLoading, StatCard } from "../components/ui";
import { BarsChart, CompletionDonut, TrendChart } from "../components/Charts";
import { CheckCircle2, Percent, TrendingUp, ListChecks } from "lucide-react";

export default function Progress() {
  const { data, loading, error, reload } = useAsync(() => analyticsApi.progress(), []);
  const [range, setRange] = useState("weekly");
  if (loading) return <PageLoading label="Crunching your numbers..." />;
  if (error) return <div className="page"><div className="container"><ErrorState message={error} onRetry={reload} /></div></div>;
  const c = data.completion;
  const head = <div className="page-head"><div><h1>Progress & analytics</h1><p>How your interview performance changes over time.</p></div><Link to="/interview/setup" className="btn btn-primary">Practice now</Link></div>;
  if (!data.trend.length) return <div className="page"><div className="container">{head}<div className="card"><EmptyState icon={BarChart3} title="No analytics yet" action={<Link to="/interview/setup" className="btn btn-primary">Start an interview</Link>}>Complete an interview and your trends, skill changes and activity will appear here.</EmptyState></div></div></div>;
  const buckets = (range === "weekly" ? data.weekly : data.monthly).map((b) => ({ ...b, average: b.average ?? 0 }));
  const imp = data.improvement;
  return (
    <div className="page"><div className="container">
      {head}
      <div className="grid-4">
        <StatCard icon={CheckCircle2} label="Completed" value={c.completed} note={`${c.in_progress} in progress`} />
        <StatCard icon={Percent} warm label="Completion rate" value={`${c.completion_rate}%`} note="Interviews finished vs started" />
        <StatCard icon={ListChecks} label="Questions answered" value={`${c.answer_rate}%`} note="Of all questions asked" />
        <StatCard icon={TrendingUp} warm label="Improvement" value={imp.points == null ? "-" : `${imp.points > 0 ? "+" : ""}${imp.points} pts`} note="Recent vs first sessions" />
      </div>
      <div className="grid-2" style={{ marginTop: 20 }}>
        <section className="card"><div className="card-head"><div><h3>Score per interview</h3><p>With your running average</p></div></div>
          <TrendChart data={data.trend.map((t, i) => ({ ...t, average: data.average_trend[i].average }))} series={[{ key: "score", name: "Interview score" }, { key: "average", name: "Running average" }]} /></section>
        <section className="card"><div className="card-head"><div><h3>Activity</h3><p>Average score by {range === "weekly" ? "week" : "month"}</p></div>
          <div className="segmented" role="group" aria-label="Range">{["weekly", "monthly"].map((r) => <button key={r} aria-pressed={range === r} onClick={() => setRange(r)}>{r === "weekly" ? "Weekly" : "Monthly"}</button>)}</div></div>
          <BarsChart data={buckets} /><p className="small muted" style={{ marginTop: 8 }}>Sessions: {buckets.map((b) => `${b.label}: ${b.sessions}`).filter((s) => !s.endsWith(": 0")).join(", ") || "none in this range"}</p></section>
      </div>
      <div className="grid-2" style={{ marginTop: 20 }}>
        <section className="card"><div className="card-head"><div><h3>Skill improvement</h3><p>First session to latest</p></div></div>
          <div className="stack" style={{ gap: 18 }}>{data.skills.map((s) => (
            <div key={s.skill}><Meter label={s.label} value={s.latest} />
              <span className="small muted">{s.gain == null || data.trend.length < 2 ? "Average " + s.average : <span className={s.gain >= 0 ? "trend-up" : "trend-down"}>{s.gain >= 0 ? "+" : ""}{s.gain} since your first session</span>}</span></div>))}</div></section>
        <div className="stack">
          <section className="card"><div className="card-head"><div><h3>Strongest skills</h3></div></div>{data.strongest.map((s) => <Meter key={s.skill} label={s.label} value={s.average} />)}</section>
          <section className="card"><div className="card-head"><div><h3>Weakest skills</h3></div></div><div className="stack">{data.weakest.map((s) => <div className="meter-row" key={s.skill}><div className="top"><span>{s.label}</span><strong>{s.average}/100</strong></div><div className="bar warm"><span style={{ width: `${s.average}%` }} /></div></div>)}</div></section>
        </div>
      </div>
      <div className="grid-2" style={{ marginTop: 20 }}>
        <section className="card"><div className="card-head"><div><h3>Interview status</h3></div></div><CompletionDonut completion={c} /></section>
        <section className="card"><div className="card-head"><div><h3>Average by interview type</h3></div></div><BarsChart data={data.by_type} height={200} /></section>
      </div>
    </div></div>
  );
}
