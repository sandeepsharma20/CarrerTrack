const API = "";

/* =====================================
   AUTHENTICATION HELPERS
===================================== */

function getToken() {
    return localStorage.getItem("access_token");
}

function saveToken(token) {
    localStorage.setItem("access_token", token);
}

function clearToken() {
    localStorage.removeItem("access_token");
}

function logout() {
    clearToken();
    window.location.replace("/ui/");
}


/* =====================================
   API REQUEST HANDLER
===================================== */

async function apiRequest(url, options = {}) {

    const headers = {
        ...(options.headers || {})
    };

    if (options.body && !headers["Content-Type"]) {
        headers["Content-Type"] = "application/json";
    }

    const token = getToken();

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    let response;

    try {

        response = await fetch(API + url, {
            ...options,
            headers
        });

    } catch (error) {

        throw new Error("Unable to connect to Flask server.");

    }

    const data = await response.json().catch(() => ({}));

    if (response.status === 401) {

        clearToken();

        if (!window.location.pathname.includes("/ui/")) {
            window.location.replace("/ui/");
        }

        throw new Error(
            data.error || data.msg || "Session expired. Please login again."
        );
    }

    if (!response.ok) {

        throw new Error(
            data.error ||
            data.message ||
            data.msg ||
            "Something went wrong."
        );

    }

    return data;
}


/* =====================================
   TOKEN VALIDATION
===================================== */

async function validateToken() {

    if (!getToken()) {
        return false;
    }

    try {

        await apiRequest("/auth/me");

        return true;

    } catch (error) {

        clearToken();

        return false;

    }

}


/* =====================================
   LOGIN
===================================== */

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = document.getElementById("email").value.trim();

        const password = document.getElementById("password").value;

        const errorElement = document.getElementById("loginError");

        const button = loginForm.querySelector("button[type='submit']");

        errorElement.textContent = "";

        button.disabled = true;
        button.textContent = "Logging in...";

        try {

            const data = await apiRequest("/auth/login", {

                method: "POST",

                body: JSON.stringify({
                    email,
                    password
                })

            });

            if (!data.access_token) {
                throw new Error("Access token not received.");
            }

            saveToken(data.access_token);

            window.location.replace("/ui/dashboard");

        } catch (error) {

            errorElement.textContent = error.message;

        } finally {

            button.disabled = false;
            button.textContent = "Login";

        }

    });

}


/* =====================================
   LOGIN PAGE TOKEN CHECK
===================================== */

if (
    loginForm &&
    getToken()
) {

    validateToken().then((isValid) => {

        if (isValid) {
            window.location.replace("/ui/dashboard");
        }

    });

}


/* =====================================
   REGISTER
===================================== */

const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const username = document.getElementById("username").value.trim();
        const email = document.getElementById("registerEmail").value.trim();
        const password = document.getElementById("registerPassword").value;

        const errorElement = document.getElementById("registerError");

        const button = registerForm.querySelector("button[type='submit']");

        errorElement.textContent = "";

        button.disabled = true;
        button.textContent = "Creating account...";

        try {

            const data = await apiRequest("/auth/register", {

                method: "POST",

                body: JSON.stringify({
                    username,
                    email,
                    password
                })

            });

            // Save JWT token
            saveToken(data.access_token);

            // Direct dashboard redirect
            window.location.replace("/ui/dashboard");

        } catch (error) {

            errorElement.textContent = error.message;

        } finally {

            button.disabled = false;
            button.textContent = "Create Account";

        }

    });

}
/* =====================================
   DASHBOARD VARIABLES
===================================== */

const jobsTable = document.getElementById("jobsTable");

let currentPage = 1;

const perPage = 10;

let searchTerm = "";


/* =====================================
   DASHBOARD AUTHENTICATION
===================================== */

async function loadDashboard() {

    if (!getToken()) {

        window.location.replace("/ui/");

        return;

    }

    try {

        // Verify logged-in user first
        const user = await apiRequest("/auth/me");

        const dashboardData = await apiRequest("/dashboard/stats");

        const stats = dashboardData.dashboard;

        const counts = stats.status_breakdown;

        updateElement("totalApplications", stats.total_applications);

        updateElement("appliedCount", counts.Applied);

        updateElement("interviewCount", counts.Interview);

        updateElement("offerCount", counts.Offer);

        updateElement("rejectedCount", counts.Rejected);

        updateElement(
            "interviewRate",
            stats.performance.interview_rate + "%"
        );

        updateElement(
            "offerRate",
            stats.performance.offer_rate + "%"
        );

        updateElement(
            "rejectionRate",
            stats.performance.rejection_rate + "%"
        );

        // Optional username display
        const usernameElement = document.getElementById("usernameDisplay");

        if (usernameElement) {
            usernameElement.textContent = user.username;
        }

        renderChart(counts, stats.total_applications);

        await loadJobs();

    } catch (error) {

        console.error("Dashboard Error:", error);

        const message = document.getElementById("dashboardError");

        if (message) {
            message.textContent = error.message;
        } else {
            alert(error.message);
        }

    }

}


/* =====================================
   SAFE DOM UPDATE
===================================== */

function updateElement(id, value) {

    const element = document.getElementById(id);

    if (element) {
        element.textContent = value ?? 0;
    }

}


/* =====================================
   STATUS CHART
===================================== */

function renderChart(counts, total) {

    const chart = document.getElementById("statusChart");

    if (!chart) return;

    chart.innerHTML = "";

    Object.entries(counts).forEach(([status, count]) => {

        const percentage = total > 0
            ? (count / total) * 100
            : 0;

        const row = document.createElement("div");

        row.className = "bar-row";

        const label = document.createElement("div");

        label.className = "bar-label";

        const name = document.createElement("span");

        name.textContent = status;

        const value = document.createElement("strong");

        value.textContent = count;

        label.append(name, value);

        const track = document.createElement("div");

        track.className = "bar-track";

        const fill = document.createElement("div");

        fill.className = "bar-fill";

        fill.style.width = percentage + "%";

        track.appendChild(fill);

        row.append(label, track);

        chart.appendChild(row);

    });

}


/* =====================================
   LOAD JOBS
===================================== */

async function loadJobs() {

    if (!jobsTable) return;

    const params = new URLSearchParams({

        page: currentPage,

        per_page: perPage,

        sort_by: "created_at",

        order: "desc"

    });

    if (searchTerm) {
        params.set("search", searchTerm);
    }

    try {

        const data = await apiRequest(`/jobs?${params.toString()}`);

        jobsTable.innerHTML = "";

        if (!data.data || data.data.length === 0) {

            jobsTable.innerHTML = `
                <tr>
                    <td colspan="4">No applications found.</td>
                </tr>
            `;

        } else {

            data.data.forEach(job => {

                const row = document.createElement("tr");

                [
                    job.company,
                    job.position,
                    job.status,
                    job.location || "-"
                ].forEach(value => {

                    const cell = document.createElement("td");

                    cell.textContent = value ?? "-";

                    row.appendChild(cell);

                });

                jobsTable.appendChild(row);

            });

        }

        const pagination = data.pagination;

        if (pagination) {

            updateElement(
                "pageInfo",
                `Page ${pagination.current_page} of ${pagination.total_pages}`
            );

            const prev = document.getElementById("prevPage");

            const next = document.getElementById("nextPage");

            if (prev) {
                prev.disabled = !pagination.has_prev;
            }

            if (next) {
                next.disabled = !pagination.has_next;
            }

        }

    } catch (error) {

        console.error("Jobs Error:", error);

        jobsTable.innerHTML = `
            <tr>
                <td colspan="4">${error.message}</td>
            </tr>
        `;

    }

}


/* =====================================
   ADD JOB FORM
===================================== */

function openJobForm() {

    const panel = document.getElementById("jobFormPanel");

    if (panel) {
        panel.hidden = false;
    }

}


function closeJobForm() {

    const panel = document.getElementById("jobFormPanel");

    if (panel) {
        panel.hidden = true;
    }

}


const jobForm = document.getElementById("jobForm");

if (jobForm) {

    jobForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const salaryValue = document.getElementById("salary").value;

        const job = {

            company: document.getElementById("company").value.trim(),

            position: document.getElementById("position").value.trim(),

            location: document.getElementById("location").value.trim() || null,

            status: document.getElementById("status").value,

            salary: salaryValue === ""
                ? null
                : Number(salaryValue)

        };

        const message = document.getElementById("jobMessage");

        try {

            const data = await apiRequest("/jobs", {

                method: "POST",

                body: JSON.stringify(job)

            });

            if (message) {
                message.textContent = data.message || "Job added successfully.";
            }

            jobForm.reset();

            closeJobForm();

            currentPage = 1;

            await loadDashboard();

        } catch (error) {

            if (message) {
                message.textContent = error.message;
            }

        }

    });

}


/* =====================================
   SEARCH
===================================== */

const searchInput = document.getElementById("searchInput");

let searchTimeout;

if (searchInput) {

    searchInput.addEventListener("input", (event) => {

        clearTimeout(searchTimeout);

        searchTerm = event.target.value.trim();

        currentPage = 1;

        searchTimeout = setTimeout(() => {

            loadJobs();

        }, 350);

    });

}


/* =====================================
   PAGINATION
===================================== */

const prevPage = document.getElementById("prevPage");

const nextPage = document.getElementById("nextPage");


if (prevPage) {

    prevPage.addEventListener("click", () => {

        if (currentPage > 1) {

            currentPage--;

            loadJobs();

        }

    });

}


if (nextPage) {

    nextPage.addEventListener("click", () => {

        currentPage++;

        loadJobs();

    });

}


/* =====================================
   LOGOUT BUTTON
===================================== */

const logoutButton = document.getElementById("logoutButton");

if (logoutButton) {

    logoutButton.addEventListener("click", logout);

}


/* =====================================
   START DASHBOARD
===================================== */

if (jobsTable) {

    loadDashboard();

}