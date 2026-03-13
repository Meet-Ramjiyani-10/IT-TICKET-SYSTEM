
import Sidebar from "../components/layout/Sidebar";
import Navbar from "../components/layout/Navbar";
import Dashboard from "../pages/admin/Dashboard";
import Agents from "../pages/admin/Agents";
import AgentProfile from "../pages/admin/AgentProfile";
import AdminTickets from "../pages/Tickets/AdminTickets";
import TicketDetails from "../pages/Tickets/TicketDetails";
import CreateTicket from "../pages/admin/CreateTicket";
import Login from "../pages/auth/Login";
import LandingPage from "../pages/auth/LandingPage";
import PageTransition from "../components/layout/PageTransition";
import { useAuth } from "../context/AuthContext";
import React from "react";
import { Routes, Route, Outlet, useLocation, Navigate } from "react-router-dom";

/*
  Route map:
    /          -> LandingPage (marketing / splash page)
    /login     -> Login (authentication)
    /dashboard -> Layout (Sidebar + Navbar) with Dashboard + TicketTable
*/

function Layout() {
  // Layout comp mounts the existing Sidebar and Navbar and renders
  // nested routes via <Outlet/>. Kept inline to minimize new files.
  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar />
      <div className="flex-1 flex flex-col bg-slate-100">
        <Navbar />
        <main className="flex-1 p-6 overflow-y-auto space-y-9">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

function RequireAuth() {
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return <div className="p-6 text-sm text-slate-500">Checking session...</div>;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return <Outlet />;
}

export default function App() {
  const location = useLocation();

  return (
    <PageTransition>
      <Routes location={location}>
        {/* Landing page at root */}
        <Route path="/" element={<LandingPage />} />

        {/* Login page */}
        <Route path="/login" element={<Login />} />

        <Route element={<RequireAuth />}>
          {/* Dashboard routes render within the existing layout */}
          <Route path="/dashboard" element={<Layout />}>
            <Route index element={<Dashboard />} />
          </Route>

          {/* Admin tickets routes */}
          <Route path="/admin/tickets" element={<Layout />}>
            <Route index element={<AdminTickets />} />
            <Route path=":id" element={<TicketDetails />} />
          </Route>

          {/* Create ticket route */}
          <Route path="/create-ticket" element={<Layout />}>
            <Route index element={<CreateTicket />} />
          </Route>

          {/* Admin agent routes */}
          <Route path="/admin/agents" element={<Layout />}>
            <Route index element={<Agents />} />
            <Route path=":id" element={<AgentProfile />} />
          </Route>
        </Route>
      </Routes>
    </PageTransition>
  );
}
