const state = {
  documents: [],
  analysisId: null,
};

const uploadForm = document.getElementById("upload-form");
const uploadOutput = document.getElementById("upload-output");
const analysisOutput = document.getElementById("analysis-output");
const chatOutput = document.getElementById("chat-output");
const chatQuestion = document.getElementById("chat-question");

uploadForm?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(uploadForm);

  const response = await fetch("/documents/upload", {
    method: "POST",
    body: formData,
  });
  const payload = await response.json();
  state.documents = payload.documents ?? [];
  uploadOutput.textContent = JSON.stringify(payload, null, 2);
});

document.getElementById("analyze-button")?.addEventListener("click", async () => {
  const jd = state.documents.find((doc) => doc.type === "jd");
  const resume = state.documents.find((doc) => doc.type === "resume");
  const refs = state.documents.filter((doc) => doc.type === "reference").map((doc) => doc.id);

  if (!jd || !resume) {
    analysisOutput.textContent = "Please upload one JD and one resume first.";
    return;
  }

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
  state.analysisId = payload.analysis_id;
  analysisOutput.textContent = JSON.stringify(payload, null, 2);
});

document.getElementById("chat-button")?.addEventListener("click", async () => {
  if (!state.analysisId) {
    chatOutput.textContent = "Run analysis before asking a follow-up question.";
    return;
  }

  const response = await fetch("/chat/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      analysis_id: state.analysisId,
      question: chatQuestion?.value || "What should the candidate emphasize?",
    }),
  });
  const payload = await response.json();
  chatOutput.textContent = JSON.stringify(payload, null, 2);
});
