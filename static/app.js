const state = {
  documents: [],
  analysis: null,
  analysisId: null,
  phase: "idle",
};

const uploadForm = document.getElementById("upload-form");
const uploadStatus = document.getElementById("upload-status");
const documentList = document.getElementById("document-list");
const analysisStatus = document.getElementById("analysis-status");
const chatStatus = document.getElementById("chat-status");
const chatQuestion = document.getElementById("chat-question");

function setPhase(phase, message = "") {
  state.phase = phase;
  if (phase === "uploading") {
    uploadStatus.textContent = message;
  }
  if (phase === "analyzing") {
    analysisStatus.textContent = message;
  }
  if (phase === "asking") {
    chatStatus.textContent = message;
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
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
      .join("")}
  `;
}

uploadForm?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(uploadForm);

  const response = await fetch("/documents/upload", {
    method: "POST",
    body: formData,
  });
  const payload = await response.json();
  state.documents = payload.documents ?? [];
  setPhase("uploading", "Documents uploaded.");
  renderDocuments(state.documents);
});

document.getElementById("analyze-button")?.addEventListener("click", async () => {
  const jd = state.documents.find((doc) => doc.type === "jd");
  const resume = state.documents.find((doc) => doc.type === "resume");
  const refs = state.documents.filter((doc) => doc.type === "reference").map((doc) => doc.id);

  if (!jd || !resume) {
    analysisStatus.textContent = "Please upload one JD and one resume first.";
    return;
  }

  setPhase("analyzing", "Generating analysis...");
  const response = await fetch("/analysis/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      jd_document_id: jd.id,
      resume_document_id: resume.id,
      reference_document_ids: refs,
    }),
  });
  const payload = await response.json();
  state.phase = "analysis-ready";
  analysisStatus.textContent = "Analysis ready.";
  renderAnalysis(payload);
});

document.getElementById("chat-button")?.addEventListener("click", async () => {
  if (!state.analysisId) {
    chatStatus.textContent = "Run analysis before asking a follow-up question.";
    return;
  }

  setPhase("asking", "Collecting supporting evidence...");
  const response = await fetch("/chat/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      analysis_id: state.analysisId,
      question: chatQuestion?.value || "What should the candidate emphasize?",
    }),
  });
  const payload = await response.json();
  chatStatus.textContent = "Answer ready.";
  renderChatAnswer(payload);
});
