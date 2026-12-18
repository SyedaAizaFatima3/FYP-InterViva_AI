import { Link } from "react-router-dom";
import { Brand } from "./TopNav";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          <div className="stack"><Brand /><p className="small" style={{ maxWidth: "36ch" }}>Interview practice with feedback you can trace back to a clear rubric.</p></div>
          <div><h4>Product</h4><ul><li><Link to="/interview/setup">Practice interview</Link></li><li><Link to="/questions">Question bank</Link></li><li><Link to="/progress">Progress & analytics</Link></li></ul></div>
          <div><h4>Account</h4><ul><li><Link to="/login">Log in</Link></li><li><Link to="/register">Register</Link></li><li><Link to="/settings">Settings</Link></li></ul></div>
          <div><h4>Company</h4><ul><li><Link to="/about">About</Link></li><li><Link to="/#faq">FAQ</Link></li></ul></div>
        </div>
        <div className="footer-bottom"><span>&copy; {new Date().getFullYear()} InterViva AI. A final year project.</span><span>Feedback is practice guidance, not a hiring decision.</span></div>
      </div>
    </footer>
  );
}
