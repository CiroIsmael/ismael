const form = document.getElementById("qa-form");
const answerEl = document.getElementById("answer");
const emailStatusEl = document.getElementById("email_status");
const pdfLinkEl = document.getElementById("pdf_link");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  answerEl.textContent = "";
  emailStatusEl.textContent = "";
  pdfLinkEl.style.display = "none";
  const question = document.getElementById("question").value.trim();
  const email = document.getElementById("email").value.trim();
  const payload = { question, email };
  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    answerEl.textContent = data.error ? `Error: ${data.error}` : (data.answer || "");
    emailStatusEl.textContent = data.email_status ? `Correo: ${data.email_status}` : "";
    if (data.download_url) {
      pdfLinkEl.href = data.download_url;
      pdfLinkEl.style.display = "inline-block";
    }
  } catch (err) {
    answerEl.textContent = "Error procesando la solicitud.";
  }
});
