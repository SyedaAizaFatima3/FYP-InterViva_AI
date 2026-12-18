export default function StatCard({ label, value, detail, icon: Icon, tone = "mint" }) {
  return <div className="stat-card"><div className={`stat-icon ${tone}`}>{Icon && <Icon size={20} />}</div><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-detail">{detail}</div></div>;
}
