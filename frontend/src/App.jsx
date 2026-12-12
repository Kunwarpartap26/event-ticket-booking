import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import AuthForm from "./AuthForm.jsx";

export default function App() {
  const [user, setUser] = useState(null);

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
    <header className="flex items-center justify-between bg-white p-4 shadow">
      <p className="font-bold">Event Tickets</p>
      <p>
        {user.name} ({user.role}){" "}
        <button className="ml-3 text-indigo-600" onClick={logout}>Log out</button>
      </p>
    </header>
  );
}
