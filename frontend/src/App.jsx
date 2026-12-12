import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import Admin from "./Admin.jsx";
import AuthForm from "./AuthForm.jsx";
import Bookings from "./Bookings.jsx";
import Events from "./Events.jsx";

export default function App() {
  const [user, setUser] = useState(null);
  const [page, setPage] = useState("Events");

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
  };

  const loadUser = useCallback(() => {
    if (localStorage.getItem("token")) api("/auth/me").then(setUser).catch(logout);
  }, []);

  useEffect(loadUser, [loadUser]);

  if (!user) return <AuthForm onLogin={loadUser} />;

  return (
    <>
    <header className="flex items-center justify-between bg-white p-4 shadow">
      <p className="font-bold">Event Tickets</p>
      <p>
        {user.name} ({user.role}){" "}
        <button className="ml-3 text-indigo-600" onClick={logout}>Log out</button>
      </p>
    </header>
    <main className="mx-auto max-w-5xl p-4">
      <nav className="mb-4 flex gap-4">
        {["Events", "My Bookings", ...(user.role === "admin" ? ["Admin"] : [])].map((name) => (
          <button key={name} onClick={() => setPage(name)}
            className={page === name ? "font-bold text-indigo-600" : "text-slate-600"}>
            {name}
          </button>
        ))}
      </nav>
      {page === "Events" && <Events />}
      {page === "My Bookings" && <Bookings />}
      {page === "Admin" && user.role === "admin" && <Admin />}
    </main>
    </>
  );
}
