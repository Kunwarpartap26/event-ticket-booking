import { useEffect, useState } from "react";
import { api } from "./api.js";

export default function Bookings() {
  const [bookings, setBookings] = useState(null);
  const [error, setError] = useState("");

  const load = () => api("/bookings/me").then(setBookings).catch((e) => setError(e.message));

  useEffect(() => { load(); }, []);

  async function cancel(id) {
    if (!window.confirm("Cancel this booking?")) return;
    try {
      await api(`/bookings/${id}/cancel`, { method: "POST" });
    } catch (e) {
      setError(e.message);
    }
    load();
  }

  return (
    <div className="space-y-3">
      {error && <p role="alert" className="text-red-600">{error}</p>}
      {bookings?.length === 0 && <p>You have no bookings yet.</p>}
      {bookings?.map((b) => (
        <article key={b.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-white p-5 shadow">
          <div>
            <h2 className="font-bold">{b.event.name}</h2>
            <p className="text-slate-600">{b.event.venue} · {new Date(b.event.starts_at).toLocaleString()}</p>
            <p>{b.tickets} ticket(s) · ₹{b.total_price} · {b.status}</p>
            <p className="text-sm text-slate-500">Booked {new Date(b.booked_at).toLocaleString()}</p>
          </div>
          {b.status === "confirmed" && new Date(b.event.starts_at) > new Date() && (
            <button className="rounded-lg border border-red-600 px-4 py-2 text-red-600" onClick={() => cancel(b.id)}>
              Cancel
            </button>
          )}
        </article>
      ))}
    </div>
  );
}
