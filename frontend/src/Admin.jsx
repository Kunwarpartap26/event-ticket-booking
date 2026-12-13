import { useEffect, useState } from "react";
import { api } from "./api.js";
import CategoryArt from "./CategoryArt.jsx";

const field = "rounded-lg border border-slate-300 bg-white p-2";
const button = "rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white";
const fields = [
  ["code", "Event code", "text"],
  ["name", "Name", "text"],
  ["venue", "Venue", "text"],
  ["starts_at", "Date and time", "datetime-local"],
  ["price", "Price (₹)", "number"],
  ["seats_available", "Seats available", "number"],
];

// datetime-local inputs need local time without a timezone
const toLocal = (iso) => {
  const date = new Date(iso);
  return new Date(date - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};

export default function Admin() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null);
  const [message, setMessage] = useState("");
  const [picked, setPicked] = useState(null);

  useEffect(() => { setPicked(null); }, [editing]);

  const load = () => api("/events").then(setEvents).catch((e) => setMessage(e.message));

  useEffect(() => { load(); }, []);

  async function run(action, success) {
    try {
      await action();
      setMessage(success);
      load();
      return true;
    } catch (e) {
      setMessage(e.message);
      return false;
    }
  }

  async function save(e) {
    e.preventDefault();
    const form = e.target;
    const data = Object.fromEntries(new FormData(form));
    const body = {
      ...data,
      starts_at: new Date(data.starts_at).toISOString(),
      // The API requires this field on update but ignores it
      seats_available: Number(editing ? editing.seats_available : data.seats_available),
    };
    const path = editing ? `/events/${editing.id}` : "/events";
    const method = editing ? "PUT" : "POST";
    if (await run(() => api(path, { method, body }), "Event saved")) {
      setEditing(null);
      form.reset();
    }
  }

  function addSeats(e, id) {
    e.preventDefault();
    const seats = Number(new FormData(e.target).get("seats"));
    run(() => api(`/events/${id}/add-seats`, { method: "POST", body: { seats } }), "Seats added");
    e.target.reset();
  }

  function remove(event) {
    if (!window.confirm(`Delete ${event.name}?`)) return;
    if (editing?.id === event.id) setEditing(null);
    run(() => api(`/events/${event.id}`, { method: "DELETE" }), "Event deleted");
  }

  return (
    <div className="space-y-4">
      <form key={editing?.id ?? "new"} onSubmit={save} onReset={() => setPicked(null)} className="grid gap-3 rounded-2xl bg-white p-5 shadow sm:grid-cols-2">
        <h2 className="text-3xl sm:col-span-2">{editing ? `Edit ${editing.name}` : "Add event"}</h2>
        {fields.filter(([name]) => !editing || name !== "seats_available").map(([name, label, type]) => (
          <label key={name} className="text-sm">
            {label}
            <input className={`${field} block w-full`} name={name} type={type} required
              min={type === "number" ? 0 : undefined} step={name === "price" ? "0.01" : undefined}
              defaultValue={editing ? (name === "starts_at" ? toLocal(editing[name]) : editing[name]) : ""} />
          </label>
        ))}
        <label className="text-sm">
          Category
          <select className={`${field} block w-full`} name="category" onChange={(e) => setPicked(e.target.value)} defaultValue={editing?.category ?? "concert"}>
            {["concert", "conference", "sports", "theatre"].map((c) => <option key={c}>{c}</option>)}
          </select>
        </label>
        <CategoryArt category={picked ?? editing?.category ?? "concert"}
          className="h-24 w-24 justify-self-center text-slate-500" />
        <div className="flex gap-3 sm:col-span-2">
          <button className={button}>{editing ? "Update" : "Add"}</button>
          {editing && <button type="button" onClick={() => setEditing(null)}>Stop editing</button>}
        </div>
      </form>
      {message && <p role="status" className="rounded-lg bg-indigo-50 p-3">{message}</p>}
      {events.map((event) => (
        <article key={event.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-white p-4 shadow relative isolate overflow-hidden">
          <CategoryArt category={event.category}
            className="absolute right-2 top-1 -z-10 h-20 w-20 text-slate-400 sm:right-1/2" />
          <p><b>{event.code}</b> · {event.name} · {event.seats_available} seats</p>
          <div className="flex flex-wrap gap-3">
            <form onSubmit={(e) => addSeats(e, event.id)} className="flex gap-2">
              <input className={`${field} w-24`} name="seats" type="number" min="1" placeholder="Seats" required />
              <button className={button}>Add seats</button>
            </form>
            <button className="text-indigo-600" onClick={() => setEditing(event)}>Edit</button>
            <button className="text-red-600" onClick={() => remove(event)}>Delete</button>
          </div>
        </article>
      ))}
    </div>
  );
}
