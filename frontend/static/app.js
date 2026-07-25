/* ─────────────────────────────────────────────────────────
   DIP Diet RAG Agent — Frontend JavaScript
   Talks to FastAPI backend at /api/*
───────────────────────────────────────────────────────── */

const API = "";          // same origin; change to full URL if separate
let sessionId = null;
let currentUserId = localStorage.getItem("dip_user_id") || null;
let chatCount = 0;

// ─────────────────────────────────
// Navigation
// ─────────────────────────────────
document.querySelectorAll(".nav-item").forEach(link => {
  link.addEventListener("click", e => {
    e.preventDefault();
    const page = link.dataset.page;
    navigateTo(page);
    document.querySelectorAll(".nav-item").forEach(l => l.classList.remove("active"));
    link.classList.add("active");
    // Close sidebar on mobile
    document.getElementById("sidebar").classList.remove("open");
  });
});

document.getElementById("menuBtn").addEventListener("click", () => {
  document.getElementById("sidebar").classList.toggle("open");
});

function navigateTo(page) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  const target = document.getElementById(`page-${page}`);
  if (target) target.classList.add("active");
  document.getElementById("pageTitle").textContent =
    { dashboard: "Dashboard", chat: "AI Assistant", "meal-plan": "Meal Plans",
      profile: "My Profile", knowledge: "Knowledge Base" }[page] || page;

  if (page === "knowledge") loadKBStats();
  if (page === "dashboard") loadDashboardStats();
}

// ─────────────────────────────────
// Health Check + Dashboard Stats
// ─────────────────────────────────
async function checkHealth() {
  try {
    const res = await fetch(`${API}/health`);
    const data = await res.json();
    const dot = document.getElementById("statusDot");
    const txt = document.getElementById("statusText");
    if (data.status === "healthy") {
      dot.classList.add("green");
      txt.textContent = `Online · ${data.llm_service}`;
    } else {
      dot.classList.add("red");
      txt.textContent = "Degraded";
    }
  } catch {
    document.getElementById("statusDot").classList.add("red");
    document.getElementById("statusText").textContent = "Offline";
  }
}

async function loadDashboardStats() {
  try {
    const res = await fetch(`${API}/api/knowledge-base/stats`);
    const data = await res.json();
    document.getElementById("statDocs").textContent = data.total_documents ?? "—";
  } catch {}
  document.getElementById("statChats").textContent = chatCount;
  // Update user badge
  updateUserBadge();
}

function updateUserBadge() {
  const badge = document.getElementById("userBadge");
  const stored = localStorage.getItem("dip_user_name");
  if (stored) {
    badge.textContent = `👤 ${stored}`;
    currentUserId = localStorage.getItem("dip_user_id");
  }
}

// ─────────────────────────────────
// Chat
// ─────────────────────────────────
document.getElementById("chatInput").addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); }
});

function sendSuggestion(text) {
  document.getElementById("chatInput").value = text;
  sendChat();
}

async function sendChat() {
  const input = document.getElementById("chatInput");
  const msg = input.value.trim();
  if (!msg) return;

  const sendBtn = document.getElementById("sendBtn");
  input.value = "";
  sendBtn.disabled = true;

  appendChatMsg("user", msg);
  const loaderId = appendChatMsg("loading", '<span class="spinner"></span> Thinking...');
  chatCount++;

  try {
    const payload = {
      user_id: currentUserId || "guest",
      message: msg,
      session_id: sessionId,
      include_sources: true,
    };

    const res = await fetch(`${API}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    // Update session ID
    sessionId = data.session_id;
    document.getElementById("sessionIdDisplay").textContent =
      sessionId ? sessionId.slice(0, 12) + "…" : "—";

    // Remove loader and show answer
    removeMsg(loaderId);
    const sourcesHtml = buildSourcesHtml(data.sources || []);
    appendChatMsg("assistant", formatAnswer(data.message) + sourcesHtml);

    document.getElementById("statChats").textContent = chatCount;
  } catch (err) {
    removeMsg(loaderId);
    appendChatMsg("assistant", `⚠️ Error: ${err.message}. Is the server running?`);
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

let msgCounter = 0;
function appendChatMsg(role, html) {
  const id = `msg-${++msgCounter}`;
  const container = document.getElementById("chatMessages");
  const avatars = { user: "🧑", assistant: "🤖", loading: "🤖" };
  const div = document.createElement("div");
  div.id = id;
  div.className = `chat-msg ${role}`;
  div.innerHTML = `
    <div class="msg-avatar">${avatars[role] || "🤖"}</div>
    <div class="msg-bubble">${html}</div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return id;
}

function removeMsg(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function formatAnswer(text) {
  if (!text) return "";
  // Bold **text**
  text = text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
  // Bullet points
  text = text.replace(/^[-•] (.+)$/gm, "<li>$1</li>");
  text = text.replace(/(<li>.*<\/li>)+/gs, "<ul>$&</ul>");
  // Line breaks
  text = text.replace(/\n\n/g, "</p><p>").replace(/\n/g, "<br>");
  return `<p>${text}</p>`;
}

function buildSourcesHtml(sources) {
  if (!sources || sources.length === 0) return "";
  const chips = sources
    .filter(s => s.relevance_score > 0.2)
    .slice(0, 3)
    .map(s =>
      `<span class="source-chip">📄 ${s.source} (${Math.round(s.relevance_score * 100)}%)</span>`
    ).join("");
  if (!chips) return "";
  return `<div class="sources-section"><div class="sources-label">Sources</div>${chips}</div>`;
}

async function clearSession() {
  if (!sessionId) return;
  try {
    await fetch(`${API}/api/chat/history/${sessionId}`, { method: "DELETE" });
  } catch {}
  sessionId = null;
  document.getElementById("sessionIdDisplay").textContent = "—";
  document.getElementById("chatMessages").innerHTML = `
    <div class="chat-msg assistant">
      <div class="msg-avatar">🤖</div>
      <div class="msg-bubble">
        Session cleared. How can I help you with DIP Diet today? 🥗
      </div>
    </div>`;
}

// ─────────────────────────────────
// Meal Plans
// ─────────────────────────────────
async function generateMealPlan() {
  const userId = document.getElementById("mpUserId").value.trim() || currentUserId;
  if (!userId) {
    showAlert("mealPlanOutput", "Please enter a User ID or create a profile first.", "error");
    return;
  }

  const days = parseInt(document.getElementById("mpDays").value);
  const special = document.getElementById("mpSpecial").value.trim();
  const output = document.getElementById("mealPlanOutput");
  output.innerHTML = `<div class="alert info"><span class="spinner"></span> Generating your personalized meal plan...</div>`;

  try {
    const payload = { user_id: userId, num_days: days, special_requirements: special || null };
    const endpoint = days === 1 ? "/api/meal-plan/daily" : "/api/meal-plan/weekly";
    const res = await fetch(`${API}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || res.statusText);
    }

    const data = await res.json();
    output.innerHTML = renderMealPlan(data, days);
  } catch (err) {
    output.innerHTML = `<div class="alert error">Error: ${err.message}</div>`;
  }
}

function renderMealPlan(data, days) {
  const daysArr = data.days || [data];  // weekly vs daily
  let html = "";

  if (data.weekly_summary) {
    html += `<div class="alert info" style="margin-bottom:16px">📋 ${data.weekly_summary}</div>`;
  }

  daysArr.forEach((day, i) => {
    html += `<div class="card day-plan-card">
      <div class="day-title">Day ${i + 1} — ${day.date}</div>`;

    day.meals.forEach(meal => {
      const typeEmoji = { breakfast: "🍎", lunch: "🥗", dinner: "🍵", mid_morning: "🫐", evening_snack: "🥜" }[meal.meal_type] || "🍽️";
      html += `<div class="meal-block">
        <span class="meal-type-label">${typeEmoji} ${meal.meal_type.toUpperCase().replace("_", " ")}</span>
        <span class="meal-time">${meal.time}</span>
        <ul class="food-list">`;
      meal.foods.forEach(food => {
        html += `<li>
          <span>${food.name} <span style="color:var(--muted);font-size:11px">(${food.quantity})</span></span>
          <span class="food-cal">${food.nutrition.calories.toFixed(0)} kcal</span>
        </li>`;
      });
      html += `</ul>`;
      if (meal.notes) html += `<div class="meal-notes">${meal.notes}</div>`;

      const totalCal = meal.foods.reduce((s, f) => s + f.nutrition.calories, 0);
      html += `<span class="total-cal-badge">Meal total: ~${totalCal.toFixed(0)} kcal</span>`;
      html += `</div>`;
    });

    if (day.daily_tips && day.daily_tips.length) {
      html += `<div style="margin-top:12px"><strong style="font-size:12px">Daily Tips</strong>
        <ul class="tips-list">`;
      day.daily_tips.forEach(tip => { html += `<li>${tip}</li>`; });
      html += `</ul></div>`;
    }

    const totalCal = day.meals.reduce((s, m) => s + m.foods.reduce((ss, f) => ss + f.nutrition.calories, 0), 0);
    html += `<div style="margin-top:10px">
      <strong>Water target: </strong>${day.water_intake_target_liters}L &nbsp;|&nbsp;
      <strong>Total day: </strong>~${totalCal.toFixed(0)} kcal
    </div>`;
    html += `</div>`;
  });

  // Shopping list
  if (data.shopping_list && data.shopping_list.length) {
    html += `<div class="card" style="margin-top:8px">
      <div class="card-title">🛒 Shopping List</div>
      <div class="shopping-tags">`;
    data.shopping_list.forEach(item => {
      html += `<span class="shopping-tag">${item}</span>`;
    });
    html += `</div></div>`;
  }

  return html;
}

async function findSubstitution() {
  const food = document.getElementById("subFood").value.trim();
  if (!food) return;
  const output = document.getElementById("subOutput");
  output.innerHTML = `<div class="alert info"><span class="spinner"></span> Finding substitutions...</div>`;

  try {
    const res = await fetch(
      `${API}/api/meal-plan/substitutions?food=${encodeURIComponent(food)}&user_id=${currentUserId || ""}`
    );
    const data = await res.json();
    output.innerHTML = `
      <div class="sub-result">
        <strong>Substitutes for "${data.original_food}":</strong>
        <div class="sub-tags">
          ${(data.dip_approved_substitutions || []).map(s => `<span class="sub-tag">✅ ${s}</span>`).join("")}
        </div>
        <p style="font-size:12px;color:var(--muted);margin-top:8px">${data.tip}</p>
      </div>`;
  } catch (err) {
    output.innerHTML = `<div class="alert error">Error: ${err.message}</div>`;
  }
}

// ─────────────────────────────────
// User Profile
// ─────────────────────────────────
async function createProfile() {
  const name = document.getElementById("pName").value.trim();
  const age = parseInt(document.getElementById("pAge").value);
  const gender = document.getElementById("pGender").value;
  const weight = parseFloat(document.getElementById("pWeight").value);
  const height = parseFloat(document.getElementById("pHeight").value);
  const activity = document.getElementById("pActivity").value;
  const goalsRaw = document.getElementById("pGoals").value.trim();
  const condRaw = document.getElementById("pConditions").value.trim();
  const allergyRaw = document.getElementById("pAllergies").value.trim();

  if (!name || !age || !gender || !weight || !height) {
    showAlert("profileResult", "Please fill all required fields (Name, Age, Gender, Weight, Height).", "error");
    return;
  }

  const validGoals = [
    "weight_loss","weight_gain","maintenance","detox",
    "diabetes_management","heart_health","gut_health"
  ];
  const goals = goalsRaw
    ? goalsRaw.split(",").map(s => s.trim()).filter(g => validGoals.includes(g))
    : ["maintenance"];

  const payload = {
    name, age, gender,
    weight_kg: weight,
    height_cm: height,
    activity_level: activity,
    diet_goals: goals.length ? goals : ["maintenance"],
    medical_conditions: condRaw ? condRaw.split(",").map(s => s.trim()).filter(Boolean) : [],
    food_allergies: allergyRaw ? allergyRaw.split(",").map(s => s.trim()).filter(Boolean) : [],
  };

  document.getElementById("profileResult").innerHTML =
    `<div class="alert info"><span class="spinner"></span> Creating profile...</div>`;

  try {
    const res = await fetch(`${API}/api/users`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (!res.ok) throw new Error(data.detail || res.statusText);

    // Save to localStorage
    localStorage.setItem("dip_user_id", data.user_id);
    localStorage.setItem("dip_user_name", data.name);
    currentUserId = data.user_id;
    updateUserBadge();

    // Calculate BMI display
    const bmi = (weight / Math.pow(height / 100, 2)).toFixed(1);
    const bmiCat = bmi < 18.5 ? "Underweight" : bmi < 25 ? "Normal" : bmi < 30 ? "Overweight" : "Obese";
    document.getElementById("bmiDisplay").innerHTML = `
      <span class="bmi-value">${bmi}</span>
      <span class="bmi-cat">${bmiCat}</span>
      <p style="font-size:12px;color:var(--muted);margin-top:8px">
        Based on Weight: ${weight}kg, Height: ${height}cm
      </p>`;

    document.getElementById("profileResult").innerHTML = `
      <div class="alert success">✅ Profile created successfully!</div>
      <div class="card" style="margin-top:12px">
        <div class="card-title">Profile Summary</div>
        <div class="profile-card-result">
          <div class="profile-field"><span class="profile-field-label">Name</span><span class="profile-field-value">${data.name}</span></div>
          <div class="profile-field"><span class="profile-field-label">Age</span><span class="profile-field-value">${data.age} years</span></div>
          <div class="profile-field"><span class="profile-field-label">BMI</span><span class="profile-field-value">${bmi} (${bmiCat})</span></div>
          <div class="profile-field"><span class="profile-field-label">Activity</span><span class="profile-field-value">${data.activity_level}</span></div>
          <div class="profile-field"><span class="profile-field-label">Goals</span><span class="profile-field-value">${(data.diet_goals || []).join(", ")}</span></div>
          <div class="profile-field"><span class="profile-field-label">Conditions</span><span class="profile-field-value">${(data.medical_conditions || []).join(", ") || "None"}</span></div>
        </div>
        <div class="user-id-box">
          <strong>Your User ID:</strong> <code>${data.user_id}</code><br>
          <small style="color:var(--muted)">Copy this ID to use in Meal Plans.</small>
        </div>
      </div>`;

    // Pre-fill meal plan user ID
    document.getElementById("mpUserId").value = data.user_id;
  } catch (err) {
    document.getElementById("profileResult").innerHTML =
      `<div class="alert error">Error: ${err.message}</div>`;
  }
}

// Live BMI update
["pWeight","pHeight"].forEach(id => {
  document.getElementById(id).addEventListener("input", () => {
    const w = parseFloat(document.getElementById("pWeight").value);
    const h = parseFloat(document.getElementById("pHeight").value);
    if (w > 0 && h > 0) {
      const bmi = (w / Math.pow(h / 100, 2)).toFixed(1);
      const cat = bmi < 18.5 ? "Underweight" : bmi < 25 ? "Normal" : bmi < 30 ? "Overweight" : "Obese";
      document.getElementById("bmiDisplay").innerHTML = `
        <span class="bmi-value">${bmi}</span>
        <span class="bmi-cat">${cat}</span>`;
    }
  });
});

// ─────────────────────────────────
// Knowledge Base
// ─────────────────────────────────
async function loadKBStats() {
  const el = document.getElementById("kbStats");
  el.innerHTML = `<span class="spinner"></span> Loading...`;
  try {
    const res = await fetch(`${API}/api/knowledge-base/stats`);
    const data = await res.json();
    el.innerHTML = `
      <div><strong>Total Documents:</strong> ${data.total_documents}</div>
      <div><strong>Collection:</strong> ${data.vector_store}</div>
      <div><strong>Embedding Model:</strong> ${data.embedding_model}</div>
      <div style="margin-top:10px">
        <button class="btn-secondary" onclick="loadKBStats()">🔄 Refresh</button>
      </div>`;
    document.getElementById("statDocs").textContent = data.total_documents;
  } catch (err) {
    el.innerHTML = `<div class="alert error">${err.message}</div>`;
  }
}

async function reloadKB() {
  const el = document.getElementById("kbReloadMsg");
  el.innerHTML = `<div class="alert info"><span class="spinner"></span> Reloading...</div>`;
  try {
    const res = await fetch(`${API}/api/knowledge-base/reload`, { method: "POST" });
    const data = await res.json();
    el.innerHTML = `<div class="alert success">✅ ${data.message}</div>`;
    loadKBStats();
  } catch (err) {
    el.innerHTML = `<div class="alert error">Error: ${err.message}</div>`;
  }
}

async function ingestText() {
  const title = document.getElementById("kbTitle").value.trim();
  const content = document.getElementById("kbContent").value.trim();
  const el = document.getElementById("kbIngestMsg");

  if (!content) {
    el.innerHTML = `<div class="alert error">Please enter document content.</div>`;
    return;
  }

  el.innerHTML = `<div class="alert info"><span class="spinner"></span> Indexing...</div>`;
  try {
    const res = await fetch(`${API}/api/ingest`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        source_type: "text",
        text_content: content,
        metadata: { title: title || "Custom Document", category: "custom" },
      }),
    });
    const data = await res.json();
    el.innerHTML = `<div class="alert success">✅ ${data.message}</div>`;
    loadKBStats();
  } catch (err) {
    el.innerHTML = `<div class="alert error">Error: ${err.message}</div>`;
  }
}

async function uploadFile() {
  const fileInput = document.getElementById("kbFile");
  const el = document.getElementById("kbUploadMsg");

  if (!fileInput.files.length) {
    el.innerHTML = `<div class="alert error">Please select a file.</div>`;
    return;
  }

  el.innerHTML = `<div class="alert info"><span class="spinner"></span> Uploading and indexing...</div>`;
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  try {
    const res = await fetch(`${API}/api/ingest/file`, {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    el.innerHTML = `<div class="alert success">✅ ${data.message}</div>`;
    loadKBStats();
  } catch (err) {
    el.innerHTML = `<div class="alert error">Error: ${err.message}</div>`;
  }
}

// ─────────────────────────────────
// Utilities
// ─────────────────────────────────
function showAlert(containerId, message, type = "info") {
  const el = document.getElementById(containerId);
  if (el) el.innerHTML = `<div class="alert ${type}">${message}</div>`;
}

// ─────────────────────────────────
// Init
// ─────────────────────────────────
checkHealth();
loadDashboardStats();
updateUserBadge();

// If user already has a saved profile, pre-fill user ID in meal plans
if (currentUserId) {
  document.getElementById("mpUserId").value = currentUserId;
}
