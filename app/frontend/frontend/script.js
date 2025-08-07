const API_BASE = "http://127.0.0.1:5000";
const form = document.getElementById("survey-form");
const statusEl = document.getElementById("status");
const resetBtn = document.getElementById("reset-btn");
const responsesBody = document.getElementById("responses-body");

function showStatus(msg, isError=false) {
  statusEl.textContent = msg;
  statusEl.style.color = isError ? "#b91c1c" : "#047857";
  setTimeout(() => { statusEl.textContent = ""; }, 3000);
}

async function fetchResponses() {
  try {
    const res = await fetch(`${API_BASE}/responses`);
    const data = await res.json();
    responsesBody.innerHTML = "";
    data.forEach(r => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${r.id}</td>
        <td>${r.name}</td>
        <td>${r.age || "-"}</td>
        <td>${r.plant}</td>
        <td>${r.address || "-"}</td>
        <td>${r.planted_date}</td>
        <td class="actions">
          <button class="delete" data-id="${r.id}" title="Delete">🗑️</button>
        </td>
      `;
      responsesBody.appendChild(tr);
    });
  } catch (e) {
    showStatus("Failed to load responses", true);
    console.error(e);
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("name").value.trim(),
    age: document.getElementById("age").value.trim(),
    plant: document.getElementById("plant").value,
    address: document.getElementById("address").value.trim(),
    // planted_date left empty to default to World Environment Day
  };

  if (!payload.name || !payload.plant) {
    showStatus("Name and plant are required", true);
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/responses`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Failed");
    showStatus(data.message || "Recorded");
    form.reset();
    fetchResponses();
  } catch (err) {
    showStatus(err.message || "Error", true);
  }
});

resetBtn.addEventListener("click", () => {
  form.reset();
});

responsesBody.addEventListener("click", async (e) => {
  const target = e.target;
  if (target.matches("button.delete")) {
    const id = target.dataset.id;
    if (!confirm("Delete this response?")) return;
    try {
      const res = await fetch(`${API_BASE}/responses/${id}`, { method: "DELETE" });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed");
      showStatus("Deleted");
      fetchResponses();
    } catch (err) {
      showStatus("Delete failed", true);
    }
  }
});

// initial load
fetchResponses();
