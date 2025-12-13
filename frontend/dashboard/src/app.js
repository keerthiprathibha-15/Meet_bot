import React, { useEffect, useState } from "react";

function MeetingDashboard() {
  const [meetings, setMeetings] = useState([]);

  useEffect(() => {
    fetch("/api/meetings")  // backend route
      .then((res) => res.json())
      .then((data) => setMeetings(data))
      .catch((err) => console.error("Error fetching meetings:", err));
  }, []);

  return (
    <div style={{ padding: "2rem", fontFamily: "Arial, sans-serif" }}>
      <h1>📅 Meeting Dashboard</h1>
      {meetings.length === 0 ? (
        <p>No meetings yet.</p>
      ) : (
        meetings.map((m, i) => (
          <div key={i} style={{
            border: "1px solid #ccc",
            borderRadius: "10px",
            padding: "1rem",
            marginBottom: "1rem"
          }}>
            <h2>{m.summary}</h2>
            <p><strong>Meeting Link:</strong> <a href={m.meet_url}>{m.meet_url}</a></p>
            
            {m.tasks && m.tasks.length > 0 && (
              <>
                <h3>Tasks</h3>
                <ul>
                  {m.tasks.map((t, j) => (
                    <li key={j}>
                      <strong>{t.task}</strong> – {t.details}  
                      {t.assignee && <> (Assigned to: {t.assignee})</>}  
                      {t.deadline_natural && <> (Deadline: {t.deadline_natural})</>}
                    </li>
                  ))}
                </ul>
              </>
            )}

            {m.deadlines && m.deadlines.length > 0 && (
              <>
                <h3>Deadlines</h3>
                <ul>
                  {m.deadlines.map((d, k) => (
                    <li key={k}>
                      {d.task} – <strong>{d.deadline_iso}</strong>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </div>
        ))
      )}
    </div>
  );
}

export default MeetingDashboard;
