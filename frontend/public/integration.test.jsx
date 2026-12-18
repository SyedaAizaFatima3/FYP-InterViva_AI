/**
 * End-to-end UI test against a RUNNING Django backend (http://127.0.0.1:8000).
 * Skipped automatically when the backend is not reachable.
 * Run:  (backend) python manage.py runserver   then   (frontend) npm test
 */
import { render, screen, fireEvent, waitFor, within, cleanup } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeAll, describe, expect, it } from "vitest";
import App from "./App";
import { AuthProvider } from "./context/AuthContext";
import { UiProvider } from "./context/UiContext";

let backendUp = false;
beforeAll(async () => {
  try { backendUp = (await fetch("http://127.0.0.1:8000/api/health/")).ok; } catch { backendUp = false; }
  window.scrollTo = () => {};
  window.matchMedia = window.matchMedia || (() => ({ matches: false, addEventListener() {}, removeEventListener() {} }));
  window.ResizeObserver = window.ResizeObserver || class { observe() {} unobserve() {} disconnect() {} };
});
afterEach(cleanup);

const mount = (path) => render(<MemoryRouter initialEntries={[path]}><UiProvider><AuthProvider><App /></AuthProvider></UiProvider></MemoryRouter>);
const type = (label, value) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const STRONG = "Situation: my final year project API was slow. My task was to fix it. I profiled the queries first, then added a database index and caching because the joins were the bottleneck. As a result response time dropped by 60% and I learned to measure before optimising. For example I used the debug toolbar to find N+1 queries.";

describe("InterViva UI against live backend", () => {
  it("runs the whole journey", async (ctx) => {
    if (!backendUp) return ctx.skip();
    localStorage.clear();

    // protected route redirects to login
    mount("/dashboard");
    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
    cleanup();

    // register through the UI
    mount("/register");
    type("Full name", "Test Candidate");
    type("Email", `ui${Date.now()}@example.com`);
    type("Target job role (optional)", "Backend Developer");
    type("Password", "Str0ng-Pass!word");
    type("Confirm password", "Str0ng-Pass!word");
    fireEvent.click(screen.getByRole("button", { name: /create account/i }));
    expect(await screen.findByText(/Welcome back, Test/i)).toBeInTheDocument();
    expect(await screen.findByText("Interviews completed")).toBeInTheDocument();
    expect(localStorage.getItem("interviva.access")).toBeTruthy();
    cleanup();

    // session persists across a reload (token restore) and profile prefill reaches setup
    mount("/interview/setup");
    await waitFor(() => expect(screen.getByLabelText("Job title")).toHaveValue("Backend Developer"));
    fireEvent.click(screen.getByRole("button", { name: /Behavioral/ }));
    fireEvent.change(screen.getByLabelText("Number of questions"), { target: { value: "3" } });
    fireEvent.click(screen.getByRole("button", { name: /start interview/i }));

    // interview session
    expect(await screen.findByText(/Question 1 of 3/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Your answer"), { target: { value: STRONG } });
    fireEvent.click(screen.getByRole("button", { name: /submit answer/i }));
    expect(await screen.findByText(/Saved to your account/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /next question/i }));
    expect(await screen.findByText(/Question 2 of 3/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /finish early/i }));
    fireEvent.click(await screen.findByRole("button", { name: /finish and get report/i }));

    // report
    expect(await screen.findByRole("heading", { name: "Performance report" }, { timeout: 15000 })).toBeInTheDocument();
    expect(screen.getByText(/Rule-based evaluator \(not AI\)/)).toBeInTheDocument();
    expect(screen.getByText("Score breakdown")).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("button", { expanded: false })[0]);
    expect(await screen.findByText("Your answer")).toBeInTheDocument();
    cleanup();

    // history, analytics, question bank, profile, settings
    mount("/history");
    expect((await screen.findAllByText("Backend Developer")).length).toBeGreaterThan(0);
    cleanup();
    mount("/progress");
    expect(await screen.findByText("Skill improvement")).toBeInTheDocument();
    cleanup();
    mount("/questions");
    expect((await screen.findAllByText(/What a strong answer covers/, {}, { timeout: 10000 })).length).toBeGreaterThan(0);
    fireEvent.change(screen.getByLabelText("Category"), { target: { value: "behavioral" } });
    await waitFor(() => expect(screen.getAllByText("Behavioral").length).toBeGreaterThan(0));
    cleanup();
    mount("/profile");
    await screen.findByText("Personal details");
    type("Location", "Lahore, Pakistan");
    fireEvent.click(screen.getByRole("button", { name: /save profile/i }));
    expect(await screen.findByText("Profile saved.")).toBeInTheDocument();
    cleanup();
    mount("/dashboard");
    expect(await screen.findByText("Recent activity")).toBeInTheDocument();
    expect(await screen.findByText("Backend Developer")).toBeInTheDocument();
    // logout
    fireEvent.click(screen.getByLabelText("Account menu"));
    fireEvent.click(screen.getByRole("menuitem", { name: /log out/i }));
    await waitFor(() => expect(localStorage.getItem("interviva.access")).toBeNull());
  });
});
