import React, { useState } from "react";
import { Routes, Route, Navigate, NavLink } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { AuthProvider, useAuth } from "./context/AuthContext.jsx";
import { CallProvider } from "./context/CallContext.jsx";
import CallModal from "./components/CallModal.jsx";
import LanguageToggle from "./components/LanguageToggle.jsx";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import ForgotPasswordPage from "./pages/ForgotPasswordPage.jsx";
import TermsPage from "./pages/TermsPage.jsx";
import PrivacyPage from "./pages/PrivacyPage.jsx";
import EmailVerificationBanner from "./components/EmailVerificationBanner.jsx";
import Footer from "./components/Footer.jsx";
import ProfileSetupPage from "./pages/ProfileSetupPage.jsx";
import SearchPage from "./pages/SearchPage.jsx";
import TodaysMatchesPage from "./pages/TodaysMatchesPage.jsx";
import ProfileDetailPage from "./pages/ProfileDetailPage.jsx";
import InterestsPage from "./pages/InterestsPage.jsx";
import ShortlistPage from "./pages/ShortlistPage.jsx";
import MessagesPage from "./pages/MessagesPage.jsx";
import PremiumPage from "./pages/PremiumPage.jsx";
import SuccessStoriesPage from "./pages/SuccessStoriesPage.jsx";
import CommunitiesIndexPage from "./pages/CommunitiesIndexPage.jsx";
import CommunityLandingPage from "./pages/CommunityLandingPage.jsx";
import ContactPage from "./pages/ContactPage.jsx";
import AdminPage from "./pages/AdminPage.jsx";

function BrandGlyph() {
  return (
    <svg width="30" height="30" viewBox="0 0 32 32" fill="none" className="brand-mark">
      <path d="M16 27s-10-6.2-10-13.6C6 8.9 9.4 6 13 6c1.6 0 3 0.7 3 0.7S17.4 6 19 6c3.6 0 7 2.9 7 7.4C26 20.8 16 27 16 27z" fill="currentColor" opacity="0.9" />
    </svg>
  );
}

// Admin accounts are pure back-office - no dating profile, no member nav,
// no access to member routes. This is where "home" means for each kind
// of account, used both for the nav brand link and route redirects.
function homeFor(user) {
  return user?.is_admin ? "/admin" : "/search";
}

function NavBar() {
  const { user, logout } = useAuth();
  const { t } = useTranslation();
  const [open, setOpen] = useState(false);
  if (!user) return null;
  return (
    <div className="topnav">
      <NavLink to={homeFor(user)} className="brand" onClick={() => setOpen(false)}>
        <BrandGlyph />
        <div>
          <div className="brand-name">{t("brand.name")}</div>
          <div className="brand-tagline">{user.is_admin ? "Admin" : t("brand.tagline")}</div>
        </div>
      </NavLink>
      <button className="nav-hamburger" aria-label="Toggle menu" onClick={() => setOpen((v) => !v)}>
        <span /><span /><span />
      </button>
      <div className={`nav-links ${open ? "open" : ""}`} onClick={() => setOpen(false)}>
        {user.is_admin ? (
          <NavLink to="/admin" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.admin")}</NavLink>
        ) : (
          <>
            <NavLink to="/search" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.search")}</NavLink>
            <NavLink to="/matches" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Matches</NavLink>
            <NavLink to="/interests" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.interests")}</NavLink>
            <NavLink to="/shortlist" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.shortlist")}</NavLink>
            <NavLink to="/messages" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.messages")}</NavLink>
            <NavLink to="/premium" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>Premium</NavLink>
            <NavLink to="/profile/setup" className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>{t("nav.myProfile")}</NavLink>
          </>
        )}
        <LanguageToggle style={{ marginLeft: "var(--space-4)" }} />
        <button className="btn btn-sm" onClick={logout} style={{ marginLeft: "var(--space-3)" }}>{t("nav.signOut")}</button>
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

// Member-facing routes (search, messages, premium, ...) - admins are
// redirected to their own dashboard instead, never seeing these pages.
function MemberGuard({ children }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  if (user.is_admin) return <Navigate to="/admin" replace />;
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
        <Route path="/" element={user ? <Navigate to={homeFor(user)} replace /> : <HomePage />} />
        <Route path="/login" element={user ? <Navigate to={homeFor(user)} replace /> : <LoginPage />} />
        <Route path="/register" element={user ? <Navigate to={homeFor(user)} replace /> : <RegisterPage />} />
        <Route path="/forgot-password" element={user ? <Navigate to={homeFor(user)} replace /> : <ForgotPasswordPage />} />
        <Route path="/terms" element={<TermsPage />} />
        <Route path="/privacy" element={<PrivacyPage />} />
        <Route path="/success-stories" element={<SuccessStoriesPage />} />
        <Route path="/communities" element={<CommunitiesIndexPage />} />
        <Route path="/communities/:slug" element={<CommunityLandingPage />} />
        <Route path="/contact" element={<ContactPage />} />
        <Route path="/profile/setup" element={<MemberGuard><ProfileSetupPage /></MemberGuard>} />
        {/* Guard, not MemberGuard - admins need to view profiles too (moderation
            context from Profiles/Verifications/Reports/Users tabs), just not
            act on them as a member - see ProfileDetailPage's own is_admin check. */}
        <Route path="/profile/:id" element={<Guard><ProfileDetailPage /></Guard>} />
        <Route path="/search" element={<MemberGuard><SearchPage /></MemberGuard>} />
        <Route path="/matches" element={<MemberGuard><TodaysMatchesPage /></MemberGuard>} />
        <Route path="/interests" element={<MemberGuard><InterestsPage /></MemberGuard>} />
        <Route path="/shortlist" element={<MemberGuard><ShortlistPage /></MemberGuard>} />
        <Route path="/messages" element={<MemberGuard><MessagesPage /></MemberGuard>} />
        <Route path="/premium" element={<MemberGuard><PremiumPage /></MemberGuard>} />
        <Route path="/admin" element={<Guard><AdminGuard><AdminPage /></AdminGuard></Guard>} />
        <Route path="*" element={<Navigate to={user ? homeFor(user) : "/"} replace />} />
      </Routes>
      {user && !user.is_admin && <CallModal />}
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <CallProvider>
        <AppInner />
      </CallProvider>
    </AuthProvider>
  );
}
