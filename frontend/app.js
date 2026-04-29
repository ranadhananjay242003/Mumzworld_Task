/**
 * MumzMatch Frontend Application
 *
 * Connects to the FastAPI backend at http://localhost:8000.
 * Renders search results, handles all UI states (loading, error, refusal,
 * recommendations), and correctly displays bilingual content.
 */

const API_BASE = "http://127.0.0.1:8000";

// ── DOM Refs ─────────────────────────────────────────────────────────────────

const queryInput     = document.getElementById("queryInput");
const searchBtn      = document.getElementById("searchBtn");
const charCount      = document.getElementById("charCount");
const searchCard     = document.getElementById("searchCard");
const resultsSection = document.getElementById("resultsSection");
const howItWorks     = document.getElementById("howItWorks");
const loadingState   = document.getElementById("loadingState");
const errorState     = document.getElementById("errorState");
const errorMessage   = document.getElementById("errorMessage");
const resultsContent = document.getElementById("resultsContent");

// Query Understanding
const quEn   = document.getElementById("quEn");
const quAr   = document.getElementById("quAr");
const quMeta = document.getElementById("quMeta");
const queryUnderstanding = document.getElementById("queryUnderstanding");

// Refusal
const refusalCard = document.getElementById("refusalCard");
const refusalEn   = document.getElementById("refusalEn");
const refusalAr   = document.getElementById("refusalAr");

// Recommendations
const recommendationsArea = document.getElementById("recommendationsArea");
const recsGrid            = document.getElementById("recsGrid");
const recsCount           = document.getElementById("recsCount");

// Caveat
const caveatCard = document.getElementById("caveatCard");
const caveatEn   = document.getElementById("caveatEn");
const caveatAr   = document.getElementById("caveatAr");

// ── State ─────────────────────────────────────────────────────────────────────

let isLoading = false;

// ── Input Listeners ───────────────────────────────────────────────────────────

queryInput.addEventListener("input", () => {
  const len = queryInput.value.length;
  charCount.textContent = `${len} / 500`;

  // Detect Arabic input — switch text direction dynamically
  const hasArabic = /[\u0600-\u06FF]/.test(queryInput.value);
  queryInput.style.direction = hasArabic ? "rtl" : "ltr";
  queryInput.style.textAlign = hasArabic ? "right" : "left";
});

queryInput.addEventListener("keydown", (e) => {
  // Submit on Ctrl+Enter or Cmd+Enter
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    submitQuery();
  }
});

// ── Example Chips ─────────────────────────────────────────────────────────────

function setExample(btn) {
  const query = btn.dataset.query;
  queryInput.value = query;
  charCount.textContent = `${query.length} / 500`;
  const hasArabic = /[\u0600-\u06FF]/.test(query);
  queryInput.style.direction = hasArabic ? "rtl" : "ltr";
  queryInput.style.textAlign = hasArabic ? "right" : "left";
  queryInput.focus();
}

// ── Main Submit ───────────────────────────────────────────────────────────────

async function submitQuery() {
  const query = queryInput.value.trim();
  if (!query || isLoading) return;

  if (query.length < 5) {
    alert("Please enter at least 5 characters.");
    return;
  }

  isLoading = true;
  searchBtn.disabled = true;
  searchBtn.querySelector(".search-btn-text").textContent = "Finding…";

  // Show results section with loading
  showSection("loading");

  try {
    const response = await fetch(`${API_BASE}/api/find-gifts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, language: "auto" }),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(errData.detail || `HTTP ${response.status}`);
    }

    const data = await response.json();
    renderResults(data);
    showSection("results");

  } catch (err) {
    errorMessage.textContent = err.message;
    showSection("error");
  } finally {
    isLoading = false;
    searchBtn.disabled = false;
    searchBtn.querySelector(".search-btn-text").textContent = "Find Gifts";
  }
}

// ── Section Management ────────────────────────────────────────────────────────

function showSection(state) {
  // state: "hero" | "loading" | "error" | "results"
  const heroSection = document.querySelector(".hero");

  if (state === "hero") {
    heroSection.style.display = "";
    resultsSection.style.display = "none";
    howItWorks.style.display = "";
    return;
  }

  heroSection.style.display = "none";
  howItWorks.style.display = "none";
  resultsSection.style.display = "";

  loadingState.style.display   = state === "loading" ? "" : "none";
  errorState.style.display     = state === "error"   ? "" : "none";
  resultsContent.style.display = state === "results" ? "" : "none";

  // Scroll to top smoothly
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetToSearch() {
  showSection("hero");
  queryInput.focus();
}

// ── Render Results ────────────────────────────────────────────────────────────

function renderResults(data) {
  // Query Understanding
  quEn.textContent = data.query_understood_en || "";
  quAr.textContent = data.query_understood_ar || "";

  // Meta tags (budget, age)
  const metaTags = [];
  if (data.budget_aed !== null && data.budget_aed !== undefined) {
    metaTags.push(`💰 Budget: AED ${data.budget_aed}`);
  }
  if (data.recipient_age_months !== null && data.recipient_age_months !== undefined) {
    metaTags.push(`👶 Age: ${formatAge(data.recipient_age_months)}`);
  }
  quMeta.innerHTML = metaTags
    .map(t => `<span class="meta-tag">${t}</span>`)
    .join("");

  // Refusal vs Recommendations
  if (data.refused) {
    refusalEn.textContent = data.refusal_reason_en || "";
    refusalAr.textContent = data.refusal_reason_ar || "";
    refusalCard.style.display = "";
    recommendationsArea.style.display = "none";
  } else {
    refusalCard.style.display = "none";
    recommendationsArea.style.display = "";
    recsCount.textContent = `${data.recommendations.length} gift${data.recommendations.length !== 1 ? "s" : ""} found`;
    renderRecommendations(data.recommendations);
  }

  // Caveat
  if (data.caveat_en) {
    caveatEn.textContent = data.caveat_en;
    caveatAr.textContent = data.caveat_ar || "";
    caveatAr.style.display = data.caveat_ar ? "" : "none";
    caveatCard.style.display = "";
  } else {
    caveatCard.style.display = "none";
  }
}

function renderRecommendations(recs) {
  recsGrid.innerHTML = "";
  recs.forEach((rec, i) => {
    const card = buildProductCard(rec, i);
    recsGrid.appendChild(card);
  });
}

function buildProductCard(rec, index) {
  const card = document.createElement("div");
  card.className = "product-card";
  card.style.animationDelay = `${index * 80}ms`;

  const conf = rec.confidence;
  const confClass = conf >= 0.75 ? "conf-high" : conf >= 0.5 ? "conf-med" : "conf-low";
  const confLabel = conf >= 0.75 ? "High" : conf >= 0.5 ? "Medium" : "Low";

  // Category CSS class (strip spaces/special chars)
  const catClass = `cat-${rec.category.replace(/[^a-zA-Z]/g, "").split(" ")[0]}`;

  card.innerHTML = `
    <div class="card-top">
      <span class="card-category ${catClass}">${rec.category}</span>
      <div class="confidence-badge ${confClass}">
        <div class="conf-dot"></div>
        ${Math.round(conf * 100)}% ${confLabel}
      </div>
    </div>

    <div class="card-name-en">${escHtml(rec.name_en)}</div>
    <div class="card-name-ar">${escHtml(rec.name_ar)}</div>

    <div class="card-price">AED ${rec.price_aed.toLocaleString("en-AE", {minimumFractionDigits: 0, maximumFractionDigits: 2})}</div>
    <div class="card-age">📅 ${escHtml(rec.age_range)}</div>

    <div class="card-divider"></div>

    <div class="card-why-label">Why this gift?</div>
    <div class="card-why-en">${escHtml(rec.why_en)}</div>
    <div class="card-why-ar">${escHtml(rec.why_ar)}</div>
  `;

  return card;
}

// ── Utilities ─────────────────────────────────────────────────────────────────

function escHtml(str) {
  const d = document.createElement("div");
  d.textContent = str || "";
  return d.innerHTML;
}

function formatAge(months) {
  if (months < 1) return `${Math.round(months * 4)} weeks`;
  if (months < 24) return `${months} month${months !== 1 ? "s" : ""}`;
  return `${Math.round(months / 12)} year${Math.round(months / 12) !== 1 ? "s" : ""}`;
}

// ── Check API on Load ─────────────────────────────────────────────────────────

window.addEventListener("DOMContentLoaded", async () => {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    const data = await res.json();
    if (!data.api_key_configured) {
      console.warn("⚠️ Backend running but GEMINI_API_KEY not set.");
    }
  } catch {
    console.warn("⚠️ Backend not reachable at", API_BASE, "— start with: uvicorn main:app --reload");
  }
});
