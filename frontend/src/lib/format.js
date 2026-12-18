export const TYPE_LABELS = {
  technical: "Technical", hr: "HR", behavioral: "Behavioral", coding: "Coding", general: "General", communication: "Communication skills",
};
export const TYPE_OPTIONS = [
  { value: "technical", label: "Technical", hint: "Concepts, tools and how things work" },
  { value: "coding", label: "Coding", hint: "Problem solving and implementation approach" },
  { value: "hr", label: "HR", hint: "Motivation, goals and fit" },
  { value: "behavioral", label: "Behavioral", hint: "Past situations, answered with STAR" },
  { value: "general", label: "General", hint: "A broad mix of professional questions" },
  { value: "communication", label: "Communication skills", hint: "Clarity, listening and teamwork" },
];
export const LEVELS = [{ value: "beginner", label: "Beginner" }, { value: "intermediate", label: "Intermediate" }, { value: "advanced", label: "Advanced" }];
export const SKILL_LABELS = { communication: "Communication", technical: "Technical knowledge", relevance: "Relevance", structure: "Answer structure", clarity: "Confidence & clarity" };

export const cap = (s) => (s ? s.charAt(0).toUpperCase() + s.slice(1) : "");
export const formatDate = (iso, opts = { day: "numeric", month: "short", year: "numeric" }) => (iso ? new Date(iso).toLocaleDateString(undefined, opts) : "-");
export const formatTime = (seconds) => `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
export const minutesLabel = (seconds) => (seconds < 60 ? `${seconds || 0} sec` : `${Math.round(seconds / 60)} min`);
export const wordCount = (text) => (text.trim() ? text.trim().split(/\s+/).length : 0);

export function scoreTone(score) {
  if (score == null) return "neutral";
  if (score >= 85) return "excellent";
  if (score >= 70) return "good";
  if (score >= 50) return "fair";
  return "low";
}
export const COLORS = { teal: "#116466", beige: "#D9B08C", peach: "#FFCB9C", charcoal: "#2C3531" };
