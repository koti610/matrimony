import React from "react";
import { Routes, Route, Navigate, NavLink } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import ForgotPasswordPage from "./pages/ForgotPasswordPage.jsx";
import EmailVerificationBanner from "./components/EmailVerificationBanner.jsx";
import ProfileSetupPage from "./pages/ProfileSetupPage.jsx";
import SearchPage from "./pages/SearchPage.jsx";
import ProfileDetailPage from "./pages/ProfileDetailPage.jsx";
import InterestsPage from "./pages/InterestsPage.jsx";
import ShortlistPage from "./pages/ShortlistPage.jsx";
import MessagesPage from "./pages/MessagesPage.jsx";
import AdminPage from "./pages/AdminPage.jsx";

function BrandGlyph() {
  return (
    <svg width="30" height="30" viewBox="0 0 32 32" fill="none" className="brand-mark">
      <path d="M16 27s-10-6.2-10-13.6C6 8.9 9.4 6 13 6c1.6 0 3 0.7 3 0.7S17.4 6 19 6c3.6 0 7 2.9 7 7.4C26 20.8 16 27 16 27z" fill="currentColor" opacity="0.9" />
    </svg>
  );
}

function NavBar() {
  const { user, logout } = useAuth();
  if (!user) return null;
  return (
    <div className="topnav">
      <NavLink to="/search" className="brand">
        <BrandGlyph />
        <div>
          <div className="brand-name">Telugu Matrimony</div>
          <div className="brand-tagline">Find your soulmate</div>
        </div>
      </NavLink>
      <div className="nav-links">
        <NavLink to="/search" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Search</NavLink>
        <NavLink to="/interests" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Interests</NavLink>
        <NavLink to="/shortlist" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Shortlist</NavLink>
        <NavLink to="/messages" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Messages</NavLink>
        <NavLink to="/profile/setup" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>My Profile</NavLink>
        {user.is_admin && <NavLink to="/admin" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Admin</NavLink>}
        <button className="btn btn-sm" onClick={logout} style={{ marginLeft: "var(--space-4)" }}>Sign out</button>
      </div>
    </div>
  );
}

function Guard({ children }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function AdminGuard({ children }) {
  const { user } = useAuth();
  if (!user?.is_admin) return <div className="page-content"><div className="empty-state">Admin access required.</div></div>;
  return children;
}

function AppInner() {
  const { user, loading } = useAuth();
  if (loading) return null;

  return (
    <div className="app-shell">
      <NavBar />
      <EmailVerificationBanner />
      <Routes>
        <Route path="/login" element={user ? <Navigate to="/search" replace /> : <LoginPage />} />
        <Route path="/register" element={user ? <Navigate to="/search" replace /> : <RegisterPage />} />
        <Route path="/forgot-password" element={user ? <Navigate to="/search" replace /> : <ForgotPasswordPage />} />
        <Route path="/profile/setup" element={<Guard><ProfileSetupPage /></Guard>} />
        <Route path="/profile/:id" element={<Guard><ProfileDetailPage /></Guard>} />
        <Route path="/search" element={<Guard><SearchPage /></Guard>} />
        <Route path="/interests" element={<Guard><InterestsPage /></Guard>} />
        <Route path="/shortlist" element={<Guard><ShortlistPage /></Guard>} />
        <Route path="/messages" element={<Guard><MessagesPage /></Guard>} />
        <Route path="/admin" element={<Guard><AdminGuard><AdminPage /></AdminGuard></Guard>} />
        <Route path="*" element={<Navigate to={user ? "/search" : "/login"} replace />} />
      </Routes>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  );
}
