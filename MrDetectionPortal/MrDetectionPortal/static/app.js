const form = document.querySelector("#jobForm");
const resultBox = document.querySelector("#resultBox");
const fillReal = document.querySelector("#fillReal");
const fillFake = document.querySelector("#fillFake");

const examples = {
  real: {
    title: "Junior Python Developer",
    location: "India, Hyderabad",
    department: "Engineering",
    salary_range: "300000-600000",
    employment_type: "Full-time",
    required_experience: "Entry level",
    required_education: "Bachelor's Degree",
    industry: "Information Technology",
    function: "Engineering",
    company_profile:
      "A registered software services company building web and data products for clients. The company has a structured hiring process, official email communication, technical interviews, and employee onboarding documentation.",
    description:
      "We are hiring a junior Python developer to work with our engineering team on backend APIs, database queries, and automation tasks. The selected candidate will collaborate with senior developers and follow agile development practices.",
    requirements:
      "Basic Python, HTML, CSS, SQL, Git, problem-solving skills, ability to learn frameworks, and good communication. Internship or academic project experience is preferred.",
    benefits:
      "Health insurance, paid leaves, training support, mentorship, and hybrid work after probation.",
    telecommuting: "0",
    has_company_logo: "1",
    has_questions: "1",
  },
  fake: {
    title: "Urgent Data Entry Work From Home - No Experience Needed",
    location: "Remote",
    department: "Online Hiring",
    salary_range: "80000-120000 per month",
    employment_type: "Part-time",
    required_experience: "No experience",
    required_education: "Any",
    industry: "Online Jobs",
    function: "Data Entry",
    company_profile: "Fast growing online company. Contact recruiter on Gmail or WhatsApp for instant joining.",
    description:
      "Urgent hiring. Earn quick money from home. No interview needed. Send documents immediately to our gmail.com address. Registration fee required for processing and account activation.",
    requirements:
      "Mobile phone, internet, no experience needed. Immediate joining after payment confirmation.",
    benefits: "Daily income, quick money, flexible work, no boss.",
    telecommuting: "1",
    has_company_logo: "0",
    has_questions: "0",
  },
};

function fillForm(data) {
  Object.entries(data).forEach(([key, value]) => {
    const field = form.elements[key];
    if (field) field.value = value;
  });
  resultBox.scrollIntoView({ behavior: "smooth", block: "center" });
}

fillReal.addEventListener("click", () => fillForm(examples.real));
fillFake.addEventListener("click", () => fillForm(examples.fake));

function formToJson(formElement) {
  const formData = new FormData(formElement);
  const data = Object.fromEntries(formData.entries());
  ["telecommuting", "has_company_logo", "has_questions"].forEach((key) => {
    data[key] = Number(data[key] || 0);
  });
  return data;
}

function listItems(items) {
  return items.map((item) => `<li>${item}</li>`).join("");
}

function renderResult(data) {
  const score = Number(data.fake_percentage || 0);
  const degrees = Math.round((score / 100) * 360);
  const levelClass = data.risk_level.toLowerCase();

  resultBox.className = "prediction-box";
  resultBox.innerHTML = `
    <div class="score-circle ${levelClass}" style="--degrees:${degrees}deg">
      <span>${score}%</span>
    </div>
    <span class="badge ${levelClass}">${data.risk_level} Risk</span>
    <h4>${data.label}</h4>
    <p>Model used: <strong>${data.model_used.replaceAll("_", " ")}</strong></p>

    <div class="flag-list">
      <h5>Red flags</h5>
      <ul>${listItems(data.red_flags || [])}</ul>
      <h5>Trust signals</h5>
      <ul>${listItems(data.green_flags || [])}</ul>
    </div>

    <div class="tips-box">
      <h4>Important note</h4>
      <p>${data.note}</p>
    </div>
  `;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submitButton = form.querySelector("button[type='submit']");
  submitButton.disabled = true;
  submitButton.textContent = "Analyzing...";

  resultBox.className = "empty-state";
  resultBox.innerHTML = `
    <div class="pulse-icon">...</div>
    <h4>Analyzing job post</h4>
    <p>Checking text patterns and job metadata.</p>
  `;

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(formToJson(form)),
    });

    if (!response.ok) {
      throw new Error("Prediction request failed");
    }

    const data = await response.json();
    renderResult(data);
  } catch (error) {
    resultBox.className = "empty-state";
    resultBox.innerHTML = `
      <div class="pulse-icon">!</div>
      <h4>Something went wrong</h4>
      <p>Please check if the Flask server is running and try again.</p>
    `;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Analyze Job Post";
  }
});
