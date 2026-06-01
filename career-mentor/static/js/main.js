const CAREERS = ["Software Engineer","Data Scientist","Cybersecurity Analyst","AI Engineer","Digital Marketer"];
const PROJECT_ICONS = ["🚀","💻","🔬","🌐","📊","🔐","🤖","📱","🎨","📡"];

const careerInput = document.getElementById("careerInput");
const suggestionsBox = document.getElementById("suggestionsBox");
const generateBtn = document.getElementById("generateBtn");
const loadingOverlay = document.getElementById("loadingOverlay");
const errorBanner = document.getElementById("errorBanner");
const errorText = document.getElementById("errorText");
const emptyState = document.getElementById("emptyState");
const resultsSection = document.getElementById("resultsSection");

// Autocomplete
careerInput.addEventListener("input", () => {
  const val = careerInput.value.trim().toLowerCase();
  if (!val) { hideSuggestions(); return; }
  const matches = CAREERS.filter(c => c.toLowerCase().includes(val));
  if (!matches.length) { hideSuggestions(); return; }
  suggestionsBox.innerHTML = matches.map(m =>
    `<div class="suggestion-item" onclick="selectCareer('${m}')">${m}</div>`
  ).join("");
  suggestionsBox.style.display = "block";
});
document.addEventListener("click", e => {
  if (!e.target.closest(".search-input-wrap")) hideSuggestions();
});
careerInput.addEventListener("keydown", e => {
  if (e.key === "Enter") { hideSuggestions(); generateRoadmap(); }
});
function hideSuggestions() { suggestionsBox.style.display = "none"; }

function selectCareer(career) {
  careerInput.value = career;
  hideSuggestions();
  generateRoadmap();
}

// Sidebar nav scroll
document.querySelectorAll(".nav-item[data-section]").forEach(item => {
  item.addEventListener("click", e => {
    e.preventDefault();
    const sec = item.dataset.section;
    document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));
    item.classList.add("active");
    const el = document.getElementById("section-" + sec) || document.getElementById("resultsSection");
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  });
});

function dismissError() { errorBanner.style.display = "none"; }

function showError(msg) {
  errorText.textContent = msg;
  errorBanner.style.display = "flex";
}

function setLoading(on) {
  if (on) {
    loadingOverlay.classList.add("active");
    generateBtn.disabled = true;
  } else {
    loadingOverlay.classList.remove("active");
    generateBtn.disabled = false;
  }
}

async function generateRoadmap() {
  const career = careerInput.value.trim();
  if (!career) {
    showError("Please enter a career goal first.");
    return;
  }
  dismissError();
  setLoading(true);
  emptyState.style.display = "none";
  resultsSection.style.display = "none";

  try {
    const res = await fetch("/api/roadmap", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ career_goal: career })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || `Server error ${res.status}`);
    }
    const data = await res.json();
    renderResults(data);
  } catch (err) {
    showError("Failed to generate roadmap: " + err.message);
    emptyState.style.display = "block";
  } finally {
    setLoading(false);
  }
}

function resetSearch() {
  resultsSection.style.display = "none";
  emptyState.style.display = "block";
  careerInput.value = "";
  careerInput.focus();
}

function getInitials(str) {
  return str.split(" ").map(w => w[0]).join("").substring(0, 2).toUpperCase();
}

function renderResults(data) {
  // Header
  document.getElementById("careerTitle").textContent = data.career || "Your Career Path";
  document.getElementById("careerSummary").textContent = data.summary || "";
  document.getElementById("careerBadge").textContent = getInitials(data.career || "CP");
  const sourceTag = document.getElementById("sourceTag");
  sourceTag.textContent = data.source === "ai" ? "✨ AI Generated" : "📋 Curated";
  sourceTag.style.color = data.source === "ai" ? "var(--green)" : "var(--cyan)";

  const skills = data.skills || [];
  const certs = data.certifications || [];
  const projects = data.projects || [];
  const tips = data.interview_tips || [];
  const roadmap = data.roadmap || [];

  // Stats
  document.getElementById("statSkills").textContent = skills.length;
  document.getElementById("statCerts").textContent = certs.length;
  document.getElementById("statProjects").textContent = projects.length;
  document.getElementById("statPhases").textContent = roadmap.length;

  // Roadmap
  const timeline = document.getElementById("roadmapTimeline");
  timeline.innerHTML = roadmap.map((phase, i) => `
    <div class="roadmap-phase">
      <div class="phase-connector">
        <div class="phase-dot">${i + 1}</div>
        <div class="phase-line"></div>
      </div>
      <div class="phase-content">
        <div class="phase-title">${phase.phase}</div>
        <div class="phase-tasks">
          ${(phase.tasks || []).map(task => `
            <div class="phase-task">
              <div class="task-check" onclick="toggleCheck(this)"></div>
              <span>${task}</span>
            </div>
          `).join("")}
        </div>
      </div>
    </div>
  `).join("");

  // Skills
  document.getElementById("skillsGrid").innerHTML = skills.map(s => `
    <div class="skill-tag">
      <div class="skill-dot"></div>
      ${s}
    </div>
  `).join("");

  // Certifications
  document.getElementById("certsList").innerHTML = certs.map((c, i) => `
    <div class="cert-item">
      <div class="cert-num">${i + 1}</div>
      <div class="cert-name">${c}</div>
      <div class="cert-arrow">→</div>
    </div>
  `).join("");

  // Projects
  document.getElementById("projectsGrid").innerHTML = projects.map((p, i) => `
    <div class="project-card">
      <div class="project-icon">${PROJECT_ICONS[i % PROJECT_ICONS.length]}</div>
      <div class="project-title">${p}</div>
      <span class="project-tag">Portfolio Project</span>
    </div>
  `).join("");

  // Interview
  document.getElementById("interviewList").innerHTML = tips.map((t, i) => `
    <div class="interview-item">
      <div class="interview-num">${i + 1}</div>
      <div class="interview-text">${t}</div>
    </div>
  `).join("");

  resultsSection.style.display = "flex";
  resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });

  // Highlight active nav
  document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));
  const roadmapNav = document.querySelector('[data-section="roadmap"]');
  if (roadmapNav) roadmapNav.classList.add("active");
}

function toggleCheck(el) {
  el.classList.toggle("checked");
}
