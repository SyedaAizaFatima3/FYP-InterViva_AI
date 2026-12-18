
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Gauge,
  Lock,
  MessageSquareText,
  Sparkles,
  Target,
} from "lucide-react";
import { ScoreRing, Meter } from "../components/ui";
import { useAuth } from "../context/AuthContext";

const FEATURES = [
  [
    Target,
    "Questions built around you",
    "Pick a role, level, difficulty and interview type. Your skills, education and job description shape the questions you get.",
  ],
  [
    Gauge,
    "A rubric you can read",
    "Every answer is scored on relevance, technical knowledge, structure, communication and clarity, with the reason beside each score.",
  ],
  [
    MessageSquareText,
    "Question-by-question feedback",
    "See strengths, what to fix, missing concepts and a better version of your answer for every question.",
  ],
  [
    BarChart3,
    "Progress you can see",
    "Score trends, weekly and monthly activity, and your strongest and weakest skills across all sessions.",
  ],
  [
    BookOpen,
    "A searchable question bank",
    "Browse technical, HR, behavioral, coding and industry questions and filter by role and difficulty.",
  ],
  [
    Lock,
    "Private by design",
    "Interviews belong to your account only. You can choose not to keep answer text or not to send it to an AI provider.",
  ],
];

const FAQ = [
  [
    "Is the feedback written by AI?",
    "It depends on how the server is configured, and the report always tells you which it is. With an AI provider connected, feedback is AI-generated. Without one, a rule-based evaluator scores your answers using a published rubric and the report is labelled as rule-based, not AI.",
  ],
  [
    "How are my answers scored?",
    "Each answer is scored from 0 to 100 on five dimensions. The rule-based evaluator looks at concept coverage, structure markers, sentence length, filler words and hedging. The full method is on the About page.",
  ],
  [
    "Can it tell if my technical answer is correct?",
    "Not reliably. The rule-based evaluator checks whether you covered the expected concepts, not whether every claim is accurate. AI feedback can judge accuracy better but can still be wrong, so treat both as guidance.",
  ],
  [
    "Does it judge my voice or body language?",
    "No. Interviews are written. Confidence and clarity are inferred from your wording only.",
  ],
  [
    "Who can see my interviews?",
    "Only you. Every request is checked against your account, and you can delete any interview at any time.",
  ],
  [
    "Is it free?",
    "InterViva AI is a university final year project and is free to run locally.",
  ],
];

const SAMPLES = [
  [
    "Walking through my answer with the rubric showed me I never mentioned a result. I added one and my structure score jumped.",
    "Sample feedback, student",
  ],
  [
    "The missing concepts list told me exactly what to revise before my technical round.",
    "Sample feedback, graduate",
  ],
  [
    "Seeing my scores on a chart after each session kept me practising every few days.",
    "Sample feedback, career changer",
  ],
];

export default function Landing() {
  const { user } = useAuth();

  return (
    <>
      {/* HERO SECTION */}
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <h1>Practice the interview before it counts.</h1>

            <p className="lead">
              Answer realistic questions for your target role and get a scored
              report that explains what worked, what did not and what to
              practice next.
            </p>

            <div className="hero-cta">
              <Link
                to={user ? "/dashboard" : "/register"}
                className="btn btn-primary btn-lg"
              >
                {user ? "Go to dashboard" : "Get started"}
                <ArrowRight size={18} />
              </Link>

              <Link
                to="/interview/setup"
                className="btn btn-secondary btn-lg"
              >
                Start free interview
              </Link>
            </div>

            <div className="hero-proof">
              <span>
                <CheckCircle2 size={17} /> Six interview types
              </span>
              <span>
                <CheckCircle2 size={17} /> Transparent scoring
              </span>
              <span>
                <CheckCircle2 size={17} /> Your data stays yours
              </span>
            </div>
          </div>

          {/* EXAMPLE REPORT */}
          <div className="sample" aria-label="Example report">
            <span className="sample-tag">Example report</span>

            <div className="sample-q">
              <small>Behavioral question</small>
              <p>
                Tell me about a time you worked successfully in a team.
              </p>
            </div>

            <p className="sample-answer">
              "In my final year project our team of four had to ship in ten
              weeks. I split the work into weekly goals and ran daily
              check-ins..."
            </p>

            <div className="sample-scores">
              <ScoreRing
                value={80}
                size={110}
                stroke={10}
                caption="overall"
              />

              <div className="stack" style={{ gap: 10 }}>
                <Meter label="Relevance" value={82} />
                <Meter label="Structure" value={74} />
                <Meter label="Communication" value={85} />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FEATURES SECTION */}
      <section className="section section-alt" id="features">
        <div className="container">
          <div className="section-head">
            <h2>Everything you need to prepare, nothing you do not</h2>
            <p>Each feature below is part of the working application.</p>
          </div>

          <div className="grid-3">
            {FEATURES.map(([Icon, title, text]) => (
              <div className="feature" key={title}>
                <span className="stat-icon">
                  <Icon size={22} />
                </span>
                <h3>{title}</h3>
                <p>{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section className="section" id="how">
        <div className="container">
          <div className="section-head">
            <h2>How it works</h2>
          </div>

          <div className="steps">
            <div className="step">
              <h3>Set up your interview</h3>
              <p>
                Choose the role, industry, level, interview type, difficulty,
                number of questions and time limit.
              </p>
            </div>

            <div className="step">
              <h3>Answer one question at a time</h3>
              <p>
                Write your answers with a timer running. Progress is saved to
                your account as you go, so you can resume later.
              </p>
            </div>

            <div className="step">
              <h3>Review your report</h3>
              <p>
                Get overall and per-question scores, strengths, gaps, improved
                answers and recommended next practice.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* SCORING EXPLANATION */}
      <section className="section section-alt">
        <div
          className="container grid-2"
          style={{ alignItems: "center", gap: 48 }}
        >
          <div>
            <div
              className="section-head"
              style={{ marginBottom: 20 }}
            >
              <h2>Why practice with structured feedback</h2>
            </div>

            <div className="stack" style={{ color: "var(--text-2)" }}>
              <p>
                Most people fail interviews on structure and specifics, not
                knowledge: answers with no example, no result or no clear
                opening.
              </p>

              <p>
                Writing answers slows you down enough to notice that. A rubric
                then shows the same gaps every time, so improvement is
                measurable rather than a feeling.
              </p>

              <Link to="/about" className="card-link">
                Read how scoring works
              </Link>
            </div>
          </div>

          <div className="card">
            <table className="rubric-table">
              <thead>
                <tr>
                  <th>Dimension</th>
                  <th>What it looks at</th>
                </tr>
              </thead>

              <tbody>
                <tr>
                  <td>Relevance</td>
                  <td>Did you answer the question that was asked?</td>
                </tr>

                <tr>
                  <td>Technical knowledge</td>
                  <td>Key concepts covered, with specifics</td>
                </tr>

                <tr>
                  <td>Structure</td>
                  <td>Order, examples, STAR, a clear close</td>
                </tr>

                <tr>
                  <td>Communication</td>
                  <td>Sentence length, filler words, tone</td>
                </tr>

                <tr>
                  <td>Confidence & clarity</td>
                  <td>Direct, assertive wording (from text only)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* SAMPLE FEEDBACK */}
      <section className="section">
        <div className="container">
          <div className="section-head">
            <h2>What learners might say</h2>
          </div>

          <div className="grid-3">
            {SAMPLES.map(([text, who]) => (
              <figure
                className="card quote"
                key={who}
                style={{ margin: 0 }}
              >
                <p>"{text}"</p>
                <footer>
                  <Sparkles size={16} /> {who}
                </footer>
              </figure>
            ))}
          </div>

          <p className="sample-note">
            These are illustrative sample comments written for this project,
            not testimonials from real users.
          </p>
        </div>
      </section>

      {/* FAQ SECTION */}
      <section className="section section-alt" id="faq">
        <div className="container">
          <div className="section-head">
            <h2>Frequently asked questions</h2>
          </div>

          <div className="faq">
            {FAQ.map(([q, a]) => (
              <details key={q}>
                <summary>{q}</summary>
                <p>{a}</p>
              </details>
            ))}
          </div>
        </div>
      </section>

      {/* FINAL CALL TO ACTION */}
      <section className="section" style={{ paddingBottom: 20 }}>
        <div className="container">
          <div className="cta-band">
            <h2>Run your first practice interview in five minutes.</h2>

            <Link
              to={user ? "/interview/setup" : "/register"}
              className="btn btn-warm btn-lg"
            >
              {user ? "Start an interview" : "Create free account"}
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
