import { Area, AreaChart, Bar, BarChart, CartesianGrid, Legend, Line, LineChart, PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Pie, PieChart, Cell } from "recharts";
import { useUi } from "../context/UiContext";
import { COLORS } from "../lib/format";

function useChartTheme() {
  const { resolvedTheme } = useUi();
  const dark = resolvedTheme === "dark";
  return {
    grid: dark ? "#2f3b36" : "#e1e6e3", text: dark ? "#b0bdb6" : "#55615b", teal: dark ? "#62c6c8" : COLORS.teal,
    beige: COLORS.beige, tooltip: { background: dark ? "#1c2320" : "#fff", border: `1px solid ${dark ? "#2f3b36" : "#dfe5e2"}`, borderRadius: 10, color: dark ? "#edf2ef" : "#1c2522", fontSize: 13 },
  };
}
const axis = (t) => ({ tick: { fill: t.text, fontSize: 12 }, axisLine: { stroke: t.grid }, tickLine: false });

export function TrendChart({ data, series = [{ key: "score", name: "Score" }], height = 260 }) {
  const t = useChartTheme();
  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer>
        <AreaChart data={data} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
          <defs><linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={t.teal} stopOpacity={0.28} /><stop offset="100%" stopColor={t.teal} stopOpacity={0} /></linearGradient></defs>
          <CartesianGrid stroke={t.grid} vertical={false} />
          <XAxis dataKey="label" {...axis(t)} /><YAxis domain={[0, 100]} {...axis(t)} />
          <Tooltip contentStyle={t.tooltip} />
          {series.length > 1 && <Legend wrapperStyle={{ fontSize: 12 }} />}
          <Area type="monotone" dataKey={series[0].key} name={series[0].name} stroke={t.teal} strokeWidth={2.5} fill="url(#g1)" dot={{ r: 3, fill: t.teal }} connectNulls />
          {series[1] && <Line type="monotone" dataKey={series[1].key} name={series[1].name} stroke={t.beige} strokeWidth={2.5} strokeDasharray="5 4" dot={false} />}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export function SkillRadar({ data, height = 280 }) {
  const t = useChartTheme();
  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer>
        <RadarChart data={data} outerRadius="72%">
          <PolarGrid stroke={t.grid} /><PolarAngleAxis dataKey="skill" tick={{ fill: t.text, fontSize: 12 }} /><PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
          <Radar dataKey="score" stroke={t.teal} fill={t.teal} fillOpacity={0.3} strokeWidth={2} />
          <Tooltip contentStyle={t.tooltip} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function BarsChart({ data, dataKey = "average", height = 240, name = "Average score", color }) {
  const t = useChartTheme();
  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
          <CartesianGrid stroke={t.grid} vertical={false} />
          <XAxis dataKey="label" {...axis(t)} /><YAxis domain={[0, 100]} {...axis(t)} />
          <Tooltip contentStyle={t.tooltip} cursor={{ fill: "rgba(128,128,128,.08)" }} />
          <Bar dataKey={dataKey} name={name} fill={color || t.teal} radius={[6, 6, 0, 0]} maxBarSize={44} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function CompletionDonut({ completion, height = 200 }) {
  const t = useChartTheme();
  const data = [{ name: "Completed", value: completion.completed, c: t.teal }, { name: "In progress", value: completion.in_progress, c: COLORS.beige }, { name: "Abandoned", value: completion.abandoned, c: "#9aa8a1" }].filter((d) => d.value > 0);
  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer>
        <PieChart><Pie data={data} dataKey="value" nameKey="name" innerRadius="58%" outerRadius="85%" paddingAngle={2} stroke="none">{data.map((d) => <Cell key={d.name} fill={d.c} />)}</Pie><Tooltip contentStyle={t.tooltip} /><Legend wrapperStyle={{ fontSize: 12 }} /></PieChart>
      </ResponsiveContainer>
    </div>
  );
}
