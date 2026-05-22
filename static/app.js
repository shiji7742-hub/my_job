const state = {
  documents: [],
  analysis: null,
  analysisId: null,
  phase: "idle",
};

const uploadForm = document.getElementById("upload-form");
const uploadStatus = document.getElementById("upload-status");
const documentList = document.getElementById("document-list");
const analyzeButton = document.getElementById("analyze-button");
const analysisStatus = document.getElementById("analysis-status");
const analysisModeBadge = document.getElementById("analysis-mode-badge");
const chatButton = document.getElementById("chat-button");
const chatStatus = document.getElementById("chat-status");
const chatQuestion = document.getElementById("chat-question");
const chatModeBadge = document.getElementById("chat-mode-badge");

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function setPhase(phase, message = "") {
  state.phase = phase;
  if (phase === "uploading") uploadStatus.textContent = message;
  if (phase === "analyzing") analysisStatus.textContent = message;
  if (phase === "asking") chatStatus.textContent = message;
}

function setReadyState(message = "") {
  uploadStatus.textContent = message;
  analysisStatus.textContent = state.documents.length ? "Ready to analyze." : "";
}

function setError(target, message) {
  target.textContent = message;
}

function renderModeBadge(target, mode = "") {
  if (!target) return;

  if (!mode) {
    target.textContent = "";
    target.dataset.state = "";
    return;
  }

  if (mode === "deepseek") {
    target.textContent = "DeepSeek Active";
    target.dataset.state = "deepseek";
    return;
  }

  target.textContent = "Demo Fallback";
  target.dataset.state = "fallback";
}

function renderDocuments(documents) {
  documentList.innerHTML = documents
    .map(
      (doc) => `
        <article class="doc-card">
          <span class="doc-type">${escapeHtml(doc.type.toUpperCase())}</span>
          <h3>${escapeHtml(doc.filename)}</h3>
          <p>Ready for analysis</p>
        </article>
      `
    )
    .join("");
}

function renderList(targetId, title, items) {
  const target = document.getElementById(targetId);
  const listItems = (items ?? [])
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("");
  target.innerHTML = `
    <h3>${escapeHtml(title)}</h3>
    <ul>${listItems || "<li>No items yet.</li>"}</ul>
  `;
}

function renderAnalysis(payload) {
  state.analysis = payload;
  state.analysisId = payload.analysis_id;
  renderModeBadge(analysisModeBadge, payload.mode);

  document.getElementById("overall-match-card").innerHTML = `
    <p class="card-label">Overall Match</p>
    <h3>${escapeHtml(payload.summary.level.toUpperCase())}</h3>
    <p>${escapeHtml(payload.summary.reason)}</p>
  `;

  renderList("strong-matches-card", "Strong Matches", payload.matches);
  renderList("gaps-card", "Gaps", payload.gaps);
  renderList("risks-card", "Risks", payload.risks);
  renderList("rewrite-card", "Suggested Resume Rewrites", payload.rewrite_suggestions);
  renderList("interview-card", "Interview Questions", payload.interview_questions);
}

function renderChatAnswer(payload) {
  renderModeBadge(chatModeBadge, payload.mode);
  document.getElementById("chat-answer-card").innerHTML = `
    <h3>Answer</h3>
    <p>${escapeHtml(payload.answer)}</p>
  `;

  document.getElementById("citations-card").innerHTML = `
    <h3>Citations</h3>
    ${(payload.citations ?? [])
      .map(
        (citation) => `
          <article class="citation-item">
            <strong>${escapeHtml(citation.source)}</strong>
            <p>${escapeHtml(citation.snippet)}</p>
          </article>
        `
      )
      .join("") || "<p>No citations returned.</p>"}
  `;
}

uploadForm?.addEventListener("submit", async (event) => {
  event.preventDefault();
  setPhase("uploading", "Uploading documents...");
  analyzeButton.disabled = true;
  chatButton.disabled = true;

  try {
    const formData = new FormData(uploadForm);
    const response = await fetch("/documents/upload", {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      throw new Error("Upload failed");
    }
    const payload = await response.json();
    state.documents = payload.documents ?? [];
    state.analysis = null;
    state.analysisId = null;
    renderModeBadge(analysisModeBadge);
    renderModeBadge(chatModeBadge);
    renderDocuments(state.documents);
    setReadyState("Documents uploaded.");
    analyzeButton.disabled = false;
  } catch (error) {
    setError(uploadStatus, "Unable to upload documents. Please try again.");
  }
});

analyzeButton?.addEventListener("click", async () => {
  const jd = state.documents.find((doc) => doc.type === "jd");
  const resume = state.documents.find((doc) => doc.type === "resume");
  const refs = state.documents.filter((doc) => doc.type === "reference").map((doc) => doc.id);

  if (!jd || !resume) {
    setError(analysisStatus, "Upload one JD and one resume before running analysis.");
    return;
  }

  setPhase("analyzing", "Generating analysis...");
  analyzeButton.disabled = true;
  chatButton.disabled = true;

  try {
    const response = await fetch("/analysis/match", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        jd_document_id: jd.id,
        resume_document_id: resume.id,
        reference_document_ids: refs,
      }),
    });
    if (!response.ok) {
      throw new Error("Analysis failed");
    }
    const payload = await response.json();
    renderAnalysis(payload);
    analysisStatus.textContent = "Analysis ready.";
    renderModeBadge(chatModeBadge);
    state.phase = "analysis-ready";
    chatButton.disabled = false;
  } catch (error) {
    setError(analysisStatus, "Unable to generate analysis right now.");
  } finally {
    analyzeButton.disabled = false;
  }
});

chatButton?.addEventListener("click", async () => {
  if (!state.analysisId) {
    setError(chatStatus, "Run analysis before asking a follow-up question.");
    return;
  }

  setPhase("asking", "Collecting supporting evidence...");
  chatButton.disabled = true;

  try {
    const response = await fetch("/chat/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        analysis_id: state.analysisId,
        question: chatQuestion?.value || "What should the candidate emphasize?",
      }),
    });
    if (!response.ok) {
      throw new Error("Follow-up failed");
    }
    const payload = await response.json();
    renderChatAnswer(payload);
    chatStatus.textContent = "Answer ready.";
  } catch (error) {
    setError(chatStatus, "Unable to answer that question right now.");
  } finally {
    chatButton.disabled = false;
  }
});
