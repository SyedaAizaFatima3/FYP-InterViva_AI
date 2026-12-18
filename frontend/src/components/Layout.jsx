import { useEffect } from "react";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import TopNav from "./TopNav";
import Footer from "./Footer";
import { PageLoading } from "./ui";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    if (hash) { setTimeout(() => document.querySelector(hash)?.scrollIntoView(), 50); } else window.scrollTo(0, 0);
  }, [pathname, hash]);
  return (
    <>
      <a href="#main" className="skip-link">Skip to content</a>
      <TopNav />
      <main id="main"><Outlet /></main>
      <Footer />
    </>
  );
}

export function ProtectedRoute() {
  const { user, ready } = useAuth();
  const location = useLocation();
  if (!ready) return <PageLoading label="Restoring your session..." />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
  return <Outlet />;
}
