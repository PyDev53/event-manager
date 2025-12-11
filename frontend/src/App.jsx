import { useEffect, useState } from "react";
import { apiFetch, setTokenCallbacks } from "./api";

const EVENT_TYPES = [
  { value: "conference", label: "Conference" },
  { value: "meetup", label: "Meetup" },
  { value: "webinar", label: "Webinar" },
  { value: "workshop", label: "Workshop" },
  { value: "other", label: "Other" },
];

function AuthPanel({ onAuth }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const path = mode === "login" ? "/auth/login/" : "/auth/register/";
      const payload =
        mode === "login"
          ? { username: form.username, password: form.password }
          : { username: form.username, email: form.email, password: form.password };
      const data = await apiFetch(path, { method: "POST", body: payload });
      onAuth({ user: data.user, tokens: data.tokens });
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <h2>{mode === "login" ? "Login" : "Register"}</h2>
        <button className="link" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Need an account? Register" : "Have an account? Login"}
        </button>
      </div>
      <form onSubmit={submit} className="form">
        <label>
          Username
          <input name="username" value={form.username} onChange={handleChange} required />
        </label>
        {mode === "register" && (
          <label>
            Email
            <input
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              required={mode === "register"}
            />
          </label>
        )}
        <label>
          Password
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            required
          />
        </label>
        {error && <p className="error">{error}</p>}
        <button type="submit" className="primary">
          {mode === "login" ? "Login" : "Register"}
        </button>
      </form>
    </div>
  );
}

function Modal({ isOpen, onClose, title, children }) {
  if (!isOpen) return null;

  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div className="modal-overlay" onClick={handleOverlayClick}>
      <div className="modal-content">
        <div className="modal-header">
          <h3>{title}</h3>
          <button className="modal-close" onClick={onClose} type="button">
            ×
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

function EventForm({ onCreate, onUpdate, eventToEdit, defaultType, onCancel }) {
  const [form, setForm] = useState({
    name: "",
    description: "",
    start_date: "",
    end_date: "",
    event_type: defaultType ?? "conference",
    capacity: 50,
  });
  const [error, setError] = useState("");

  // Populate form when editing
  useEffect(() => {
    if (eventToEdit) {
      // Format datetime for datetime-local input (YYYY-MM-DDTHH:mm)
      const formatDateTime = (dateString) => {
        if (!dateString) return "";
        const date = new Date(dateString);
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");
        const hours = String(date.getHours()).padStart(2, "0");
        const minutes = String(date.getMinutes()).padStart(2, "0");
        return `${year}-${month}-${day}T${hours}:${minutes}`;
      };

      setForm({
        name: eventToEdit.name || "",
        description: eventToEdit.description || "",
        start_date: formatDateTime(eventToEdit.start_date),
        end_date: formatDateTime(eventToEdit.end_date),
        event_type: eventToEdit.event_type || "conference",
        capacity: eventToEdit.capacity || 50,
      });
    } else {
      setForm({
        name: "",
        description: "",
        start_date: "",
        end_date: "",
        event_type: defaultType ?? "conference",
        capacity: 50,
      });
    }
  }, [eventToEdit, defaultType]);

  const handleChange = (e) => {
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const payload = {
        ...form,
        capacity: Number(form.capacity),
      };
      
      if (eventToEdit) {
        await onUpdate(eventToEdit.id, payload);
      } else {
        await onCreate(payload);
        setForm({
          name: "",
          description: "",
          start_date: "",
          end_date: "",
          event_type: defaultType ?? "conference",
          capacity: 50,
        });
      }
      onCancel(); // Close modal on success
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label>
        Name
        <input name="name" value={form.name} onChange={handleChange} required />
      </label>
      <label>
        Description
        <textarea name="description" value={form.description} onChange={handleChange} />
      </label>
      <label>
        Start
        <input
          type="datetime-local"
          name="start_date"
          value={form.start_date}
          onChange={handleChange}
          required
        />
      </label>
      <label>
        End
        <input
          type="datetime-local"
          name="end_date"
          value={form.end_date}
          onChange={handleChange}
          required
        />
      </label>
      <label>
        Type
        <select name="event_type" value={form.event_type} onChange={handleChange}>
          {EVENT_TYPES.map((t) => (
            <option key={t.value} value={t.value}>
              {t.label}
            </option>
          ))}
        </select>
      </label>
      <label>
        Capacity
        <input
          type="number"
          name="capacity"
          min="1"
          value={form.capacity}
          onChange={handleChange}
          required
        />
      </label>
      {error && <p className="error">{error}</p>}
      <div style={{ display: "flex", gap: "8px", marginTop: "12px" }}>
        <button className="primary" type="submit">
          {eventToEdit ? "Update" : "Create"}
        </button>
        <button type="button" className="secondary" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}

function EventList({ events, onRegister, onUnregister, onEdit, onDelete, currentUser }) {
  if (events.length === 0) {
    return (
      <div className="card">
        <p>No events yet.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="table-container">
        <table className="events-table">
          <thead>
            <tr>
              <th>Type</th>
              <th>Title</th>
              <th>Host</th>
              <th>Capacity</th>
              <th>Register</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {events.map((event) => {
              const attending = event.attendees.some((a) => a.id === currentUser?.id);
              const full = event.attendee_count >= event.capacity;
              const isOwner = event.created_by?.id === currentUser?.id;
              return (
                <tr key={event.id}>
                  <td>
                    <span className="tag">{event.event_type}</span>
                  </td>
                  <td>
                    <strong>{event.name}</strong>
                    <br />
                    <small className="meta">
                      {new Date(event.start_date).toLocaleString()} –{" "}
                      {new Date(event.end_date).toLocaleString()}
                    </small>
                  </td>
                  <td>{event.created_by?.username ?? "Unknown"}</td>
                  <td>
                    {event.attendee_count}/{event.capacity}
                  </td>
                  <td>
                    {attending ? (
                      <button
                        onClick={() => onUnregister(event.id)}
                        className="secondary small"
                        title="Unregister from event"
                      >
                        Unregister
                      </button>
                    ) : (
                      <button
                        onClick={() => onRegister(event.id)}
                        className="primary small"
                        // disabled={full || new Date(event.end_date) < new Date()}
                        title={
                          full
                            ? "Already Filled"
                            : new Date(event.end_date) < new Date()
                            ? "Already Ended"
                            : new Date(event.start_date) < new Date()
                            ? "Already Started"
                            : "Register for event"
                        }
                      >
                        Register
                      </button>
                    )}
                  </td>
                  <td>
                    {isOwner && (
                      <div className="table-actions">
                        <button
                          onClick={() => onEdit(event)}
                          className="secondary small"
                          title="Edit event"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => onDelete(event.id)}
                          className="danger small"
                          title="Delete event"
                        >
                          Delete
                        </button>
                      </div>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function App() {
  const [user, setUser] = useState(() => {
    const stored = localStorage.getItem("event_user");
    return stored ? JSON.parse(stored) : null;
  });
  const [tokens, setTokens] = useState(() => {
    try {
      const stored = localStorage.getItem("event_tokens");
      if (!stored) return null;
      const parsed = JSON.parse(stored);
      // Validate that tokens are strings
      if (parsed && typeof parsed.access === "string" && typeof parsed.refresh === "string") {
        return parsed;
      }
      return null;
    } catch {
      return null;
    }
  });
  const [events, setEvents] = useState([]);
  const [filters, setFilters] = useState({ status: "future", event_type: "", start_date: "", host: "" });
  const [hosts, setHosts] = useState([]);
  const [error, setError] = useState("");
  const [editingEvent, setEditingEvent] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);

  // Set up token refresh callbacks
  useEffect(() => {
    setTokenCallbacks(
      // Refresh token getter - ensure it returns a string
      () => {
        const refresh = tokens?.refresh;
        return typeof refresh === "string" ? refresh : null;
      },
      // Token updater - merges new tokens with existing ones
      (newTokens) => {
        const updatedTokens = {
          access: typeof newTokens.access === "string" ? newTokens.access : tokens?.access,
          refresh: typeof newTokens.refresh === "string" ? newTokens.refresh : tokens?.refresh || tokens?.refresh,
        };
        // Only update if we have valid string tokens
        if (typeof updatedTokens.access === "string") {
          setTokens(updatedTokens);
          localStorage.setItem("event_tokens", JSON.stringify(updatedTokens));
        }
      }
    );
  }, [tokens]);

  useEffect(() => {
    if (!tokens?.access) return;
    loadEvents();
    loadHosts();
  }, [tokens, filters]);

  const loadEvents = async (tokenOverride = null) => {
    const token = tokenOverride ?? tokens?.access;
    if (!token || typeof token !== "string") return;
    // Don't clear error here - let it persist for non-registration errors
    try {
      const params = new URLSearchParams();
      if (filters.status) params.append("status", filters.status);
      if (filters.event_type) params.append("event_type", filters.event_type);
      if (filters.start_date) params.append("start_date", filters.start_date);
      if (filters.host) params.append("host", filters.host);
      const data = await apiFetch(`/events/?${params.toString()}`, { token });
      setEvents(data);
      // Only clear error on successful load if it was a load error
      // Don't clear registration errors here
    } catch (err) {
      // Only set error for load failures, not registration errors
      if (!err.message.includes("Already") && !err.message.includes("Filled") && !err.message.includes("Ended") && !err.message.includes("Started")) {
        setError(err.message);
      }
    }
  };

  const loadHosts = async () => {
    try {
      const data = await apiFetch("/events/hosts/", { token: tokens?.access });
      setHosts(data);
    } catch (err) {
      console.error("Failed to load hosts:", err);
    }
  };


  const handleAuth = ({ user: u, tokens: t }) => {
    setUser(u);
    setTokens(t);
    localStorage.setItem("event_tokens", JSON.stringify(t));
    localStorage.setItem("event_user", JSON.stringify(u));
    // Load events with the new tokens immediately
    if (t?.access) {
      loadEvents(t.access);
    }
  };

  const createEvent = async (payload) => {
    if (!tokens?.access || typeof tokens.access !== "string") {
      setError("Not authenticated");
      return;
    }
    try {
      const body = {
        ...payload,
        start_date: payload.start_date,
        end_date: payload.end_date,
      };
      const data = await apiFetch("/events/", { method: "POST", body, token: tokens.access });
      setEvents((evts) => [...evts, data]);
      setShowCreateModal(false);
    } catch (err) {
      setError(err.message);
      throw err; // Re-throw to let form handle it
    }
  };

  const updateEvent = async (eventId, payload) => {
    if (!tokens?.access || typeof tokens.access !== "string") {
      setError("Not authenticated");
      return;
    }
    try {
      const body = {
        ...payload,
        start_date: payload.start_date,
        end_date: payload.end_date,
      };
      const data = await apiFetch(`/events/${eventId}/`, {
        method: "PATCH",
        body,
        token: tokens.access,
      });
      setEvents((evts) => evts.map((e) => (e.id === eventId ? data : e)));
      setShowEditModal(false);
      setEditingEvent(null);
      await loadEvents(); // Refresh to get updated data
    } catch (err) {
      setError(err.message);
      throw err; // Re-throw to let form handle it
    }
  };

  const handleEditClick = (event) => {
    setEditingEvent(event);
    setShowEditModal(true);
  };

  const deleteEvent = async (eventId) => {
    if (!tokens?.access || typeof tokens.access !== "string") {
      setError("Not authenticated");
      return;
    }
    if (!window.confirm("Are you sure you want to delete this event?")) {
      return;
    }
    try {
      await apiFetch(`/events/${eventId}/`, {
        method: "DELETE",
        token: tokens.access,
      });
      setEvents((evts) => evts.filter((e) => e.id !== eventId));
      await loadEvents(); // Refresh the list
    } catch (err) {
      setError(err.message);
    }
  };

  const register = async (eventId) => {
    if (!tokens?.access || typeof tokens.access !== "string") {
      alert("Not authenticated");
      return;
    }
    // Clear any previous errors before attempting registration
    setError("");
    try {
      await apiFetch(`/events/${eventId}/register/`, { method: "POST", token: tokens.access });
      // Refresh events list after successful registration
      await loadEvents();
    } catch (err) {
      // Extract clean error message (handle array format if present)
      let errorMessage = err.message || "Failed to register for event";
      
      // Clean up error message if it's in array format like "['Already Started']"
      if (errorMessage.startsWith("['") && errorMessage.endsWith("']")) {
        errorMessage = errorMessage.slice(2, -2);
      } else if (errorMessage.startsWith('["') && errorMessage.endsWith('"]')) {
        errorMessage = errorMessage.slice(2, -2);
      }
      
      // Only show alert for registration errors, don't set persistent error message
      alert(errorMessage);
      // Don't set error state - we only want alerts for registration errors
    }
  };

  const unregister = async (eventId) => {
    if (!tokens?.access || typeof tokens.access !== "string") {
      alert("Not authenticated");
      return;
    }
    try {
      await apiFetch(`/events/${eventId}/unregister/`, { method: "POST", token: tokens.access });
      await loadEvents();
    } catch (err) {
      alert(err.message);
    }
  };

  const logout = () => {
    setUser(null);
    setTokens(null);
    localStorage.removeItem("event_tokens");
    localStorage.removeItem("event_user");
    setEvents([]);
  };

  return (
    <div className="layout">
      <header className="hero">
        <div>
          <h1>Event Manager</h1>
          <p>JWT-protected API with React demo client.</p>
        </div>
        {tokens?.access ? (
          <div className="user-pill">
            <span>{user?.username || "User"}</span>
            <button onClick={logout} className="secondary">
              Logout
            </button>
          </div>
        ) : null}
      </header>

      {!tokens?.access ? (
        <AuthPanel onAuth={handleAuth} />
      ) : (
        <>
          <div className="filters card">
            <h3>Filters</h3>
            <div className="filter-row">
              <label>
                Status
                <select
                  value={filters.status}
                  onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}
                >
                  <option value="">Any</option>
                  <option value="future">Future</option>
                  <option value="past">Past</option>
                </select>
              </label>
              <label>
                Type
                <select
                  value={filters.event_type}
                  onChange={(e) => setFilters((f) => ({ ...f, event_type: e.target.value }))}
                >
                  <option value="">Any</option>
                  {EVENT_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Date
                <input
                  type="date"
                  value={filters.start_date}
                  onChange={(e) => setFilters(f => ({ ...f, start_date: e.target.value }))}
                />
              </label>

              <label>
                Host
                <select
                  value={filters.host}
                  onChange={(e) =>
                    setFilters((f) => ({ ...f, host: e.target.value }))
                  }
                >
                  <option value="">Any</option>
                  {hosts.map((h) => (
                    <option key={h} value={h}>{h}</option>
                  ))}
                </select>
              </label>

              <button className="secondary" onClick={loadEvents}>
                Refresh
              </button>
            </div>
          </div>

          <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Events</h3>
            <button className="primary" onClick={() => setShowCreateModal(true)}>
              + Create Event
            </button>
          </div>
          {error && <p className="error">{error}</p>}
          <EventList
            events={events}
            onRegister={register}
            onUnregister={unregister}
            onEdit={handleEditClick}
            onDelete={deleteEvent}
            currentUser={user}
          />

          {/* Create Event Modal */}
          <Modal
            isOpen={showCreateModal}
            onClose={() => setShowCreateModal(false)}
            title="Create Event"
          >
            <EventForm
              onCreate={createEvent}
              onUpdate={updateEvent}
              eventToEdit={null}
              defaultType={filters.event_type || "conference"}
              onCancel={() => setShowCreateModal(false)}
            />
          </Modal>

          {/* Edit Event Modal */}
          <Modal
            isOpen={showEditModal}
            onClose={() => {
              setShowEditModal(false);
              setEditingEvent(null);
            }}
            title="Edit Event"
          >
            <EventForm
              onCreate={createEvent}
              onUpdate={updateEvent}
              eventToEdit={editingEvent}
              defaultType={filters.event_type || "conference"}
              onCancel={() => {
                setShowEditModal(false);
                setEditingEvent(null);
              }}
            />
          </Modal>
        </>
      )}
    </div>
  );
}

