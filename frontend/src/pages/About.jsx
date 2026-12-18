import { Link } from "react-router-dom";

const ROWS = [
  ["Technical / Coding", "30%", "30%", "15%", "15%", "10%"],
  ["Behavioral", "25%", "10%", "30%", "20%", "15%"],
  ["HR", "30%", "10%", "20%", "25%", "15%"],
  ["General", "30%", "20%", "20%", "20%", "10%"],
  ["Communication skills", "25%", "5%", "20%", "35%", "15%"],
];

export default function About() {
  return (
    <div className="page">
      <div className="container-narrow prose">
        <h1 style={{ color: "var(--text)" }}>About InterViva AI</h1>
        <p>InterViva AI is an AI-based personalised interview preparation and performance assessment system, built as a final year project at the University of Lahore by Syeda Aiza Fatima and Sadia Allah Ditta under the supervision of Mr. Tahir Ilyas.</p>
        <h2>How the system works</h2>
        <p>The React frontend talks to a Django REST backend over JWT-authenticated requests. The backend generates questions from your profile, stores your answers, evaluates them and builds a report. AI provider keys live only on the server.</p>
        <h2>Two evaluators, always labelled</h2>
        <p><strong>AI evaluator.</strong> When an OpenAI-compatible provider is configured and you allow it in Settings, your answers are sent to that provider with the same rubric. The report is labelled "AI-generated feedback".</p>
        <p><strong>Rule-based evaluator.</strong> Otherwise, a deterministic rubric scores the text of each answer. The report is labelled "Rule-based evaluator (not AI)". It measures concept coverage against the question's expected concepts, answer length, linking words, STAR parts for behavioral questions, sentence length, filler words, hedging, action verbs and professional tone.</p>
        <h2>Overall score weights</h2>
        <p>Each dimension is scored 0 to 100, then combined using weights that depend on the interview type.</p>
        <div className="card table-wrap" style={{ padding: 0 }}>
          <table className="table" style={{ minWidth: 560 }}>
            <thead><tr><th>Interview type</th><th>Relevance</th><th>Technical</th><th>Structure</th><th>Communication</th><th>Clarity</th></tr></thead>
            <tbody>{ROWS.map((r) => <tr key={r[0]}>{r.map((c, i) => <td key={i}>{c}</td>)}</tr>)}</tbody>
          </table>
        </div>
        <h2>Limits you should know about</h2>
        <p>The rule-based evaluator cannot verify that a technical claim is true. Confidence and clarity are judged from wording only; no audio or video is analysed. Scores are practice guidance and not a prediction of hiring outcomes.</p>
        <p><Link to="/interview/setup" className="btn btn-primary">Start a practice interview</Link></p>
      </div>
    </div>
  );
}
