import { useEffect, useState } from "react";
import { api } from "./api.js";
import CategoryArt from "./CategoryArt.jsx";

const field = "rounded-lg border border-slate-300 bg-white p-2";
const button = "rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white disabled:bg-slate-300";
const categories = ["concert", "conference", "sports", "theatre"];

function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState(1);
  const soldOut = event.seats_available === 0;
  const started = new Date(event.starts_at) <= new Date();

  function submit(e) {
    e.preventDefault();
    onBook(event, Number(tickets));
  }

  return (
    <article className="flex flex-col gap-2 rounded-3xl border-2 border-black bg-white p-5 relative isolate overflow-hidden">
      <CategoryArt category={event.category} className={`absolute inset-0 -z-10 m-auto h-56 w-56 ${soldOut || started ? "text-slate-200" : "text-slate-400"}`} />
      <p className="self-start rounded-full border border-black px-3 py-1 text-sm capitalize">{event.category}</p>
      <h2 className="text-4xl">{event.name}</h2>
      <p className="text-slate-600">{event.venue}</p>
      <p className="text-slate-600">{new Date(event.starts_at).toLocaleString()}</p>
      <div className="my-2 flex items-center justify-between">
        <span className="rounded-lg bg-lime px-3 py-1 text-xl font-bold">₹{event.price}</span>
        <span>{event.seats_available} seats left</span>
      </div>
      <form onSubmit={submit} className="mt-auto flex gap-2">
        <input className={`${field} w-24`} type="number" min="1" max={event.seats_available}
          value={tickets} onChange={(e) => setTickets(e.target.value)}
          disabled={soldOut || started} aria-label="Number of tickets" required />
        <button className={button} disabled={soldOut || started}>
          {soldOut ? "Sold out" : started ? "Started" : "Book"}
        </button>
      </form>
    </article>
  );
}

export default function Events() {
  const [events, setEvents] = useState(null);
  const [query, setQuery] = useState("");
  const [message, setMessage] = useState("");

  const load = (search) =>
    api(`/events/search?${search}`).then(setEvents).catch((e) => setMessage(e.message));

  useEffect(() => { load(query); }, [query]);

  function search(e) {
    e.preventDefault();
    setMessage("");
    const filled = [...new FormData(e.target)].filter(([, value]) => value);
    const next = new URLSearchParams(filled).toString();
    next === query ? load(next) : setQuery(next);
  }

  async function book(event, tickets) {
    try {
      await api(`/events/${event.id}/book`, { method: "POST", body: { tickets } });
      setMessage(`Booked ${tickets} ticket(s) for ${event.name}`);
    } catch (e) {
      setMessage(e.message);
    }
    load(query);
  }

  return (
    <>
      <section className="mb-6 rounded-3xl bg-indigo-600 p-6 text-white sm:p-10">
        <h1 className="text-6xl leading-none sm:text-8xl">Find your<br />next night out</h1>
        <p className="mt-3">Concerts, conferences, sports and theatre.</p>
      </section>
      <form onSubmit={search} onReset={() => setQuery("")} className="flex flex-wrap items-end gap-2">
        <input className={field} name="name" placeholder="Event name" />
        <input className={field} name="venue" placeholder="Venue" />
        <select className={field} name="category" aria-label="Category">
          <option value="">All categories</option>
          {categories.map((c) => <option key={c}>{c}</option>)}
        </select>
        <label className="text-sm">From (UTC)<input className={`${field} block`} type="date" name="date_from" /></label>
        <label className="text-sm">To (UTC)<input className={`${field} block`} type="date" name="date_to" /></label>
        <input className={`${field} w-28`} type="number" min="0" step="0.01" name="min_price" placeholder="Min ₹" />
        <input className={`${field} w-28`} type="number" min="0" step="0.01" name="max_price" placeholder="Max ₹" />
        <button className={button}>Search</button>
        <button type="reset" className="px-2 text-indigo-600">Clear</button>
      </form>
      {message && <p role="status" className="mt-4 rounded-lg bg-indigo-50 p-3">{message}</p>}
      {events?.length === 0 && <p className="mt-6">No events found.</p>}
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events?.map((event) => <EventCard key={event.id} event={event} onBook={book} />)}
      </div>
    </>
  );
}
