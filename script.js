let selectedImage = null;
let dashboardData = null;
let aiPrediction = null;

const badgeInfo = {
    "Bee": "🐝",
    "Rabbit": "🐰",
    "Fox": "🦊",
    "Deer": "🦌",
    "Dolphin": "🐬",
    "Owl": "🦉",
    "Panda": "🐼",
    "Sea Turtle": "🐢",
    "Tiger": "🐯"
};

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

/* NAVIGATION */

const sectionTitles = {
    dashboard: "Dashboard",
    finder: "Recycling Finder",
    ai: "AI Recognition",
    recycle: "Recycle & Earn",
    badges: "Badge Collection",
    history: "Recycling History",
    guide: "Recycling Guide"
};

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        showSection(button.dataset.section);
    });
});

function showSection(sectionName) {
    document.querySelectorAll(".page-section").forEach(section => {
        section.classList.remove("active");
    });

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.section === sectionName
        );
    });

    const section = document.getElementById(sectionName);

    if (section) {
        section.classList.add("active");
    }

    document.getElementById("breadcrumbName").textContent =
        sectionTitles[sectionName] || "Dashboard";

    const titleMap = {
        dashboard: "Good things grow here.",
        finder: "Let's sort it out.",
        ai: "A little help from AI.",
        recycle: "Turn actions into impact.",
        badges: "Your badge garden.",
        history: "Every little action.",
        guide: "Know your materials."
    };

    document.getElementById("pageTitle").textContent =
        titleMap[sectionName] || "EcoSort";

    window.scrollTo({ top: 0, behavior: "smooth" });
}

/* API HELPER */

async function getJSON(url) {
    const response = await fetch(url);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.message || data.error || "Something went wrong."
        );
    }

    return data;
}

/* DASHBOARD */

async function loadDashboard() {
    try {
        dashboardData = await getJSON("/dashboard");

        document.getElementById("totalPoints").textContent =
            dashboardData.total_points ?? 0;

        const history = dashboardData.history || [];

        document.getElementById("itemsRecycled").textContent =
            history.length;

        document.getElementById("badgeTotal").textContent =
            dashboardData.badge_count ?? 0;

        document.getElementById("ecoFact").textContent =
            dashboardData.environmental_fact ||
            "Recycling helps reduce landfill waste.";

        renderRecent(history);
        renderHistory(history);
        renderBadges(dashboardData.badges || {});

    } catch (error) {
        console.error("Dashboard loading error:", error);

        document.getElementById("ecoFact").textContent =
            "Could not load dashboard data. Check that Flask is running.";
    }
}

function renderRecent(history) {
    const container = document.getElementById("recentActivity");
    const recent = [...history].reverse().slice(0, 3);

    if (!recent.length) {
        container.innerHTML =
            '<div class="empty-state">No recycling recorded yet. Your first action can start here!</div>';
        return;
    }

    container.innerHTML = recent.map(entry => `
        <div class="history-entry">
            <div class="history-symbol">♻</div>
            <div>
                <strong>${escapeHTML(entry.item)}</strong>
                <p>${escapeHTML(entry.category)} · ${escapeHTML(entry.date)}</p>
            </div>
            <div class="history-points">
                +${Number(entry.points) || 0} ✦
            </div>
        </div>
    `).join("");
}

/* SEARCH */

async function searchItem() {
    const itemName =
        document.getElementById("itemInput").value.trim();

    const resultBox =
        document.getElementById("searchResult");

    if (!itemName) {
        showResult(resultBox, "Please enter an item to search.", true);
        return;
    }

    resultBox.classList.remove("hidden");
    resultBox.textContent = "Searching the recycling database...";

    try {
        const response = await fetch("/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ item: itemName })
        });

        const data = await response.json();

        if (!data.success) {
            showResult(
                resultBox,
                data.message || "Item not found.",
                true
            );
            return;
        }

        const recyclableText = data.recyclable
            ? "This item is listed as recyclable."
            : "This item is listed as not recyclable.";

        const safeItem = escapeHTML(data.item);
        const safeCategory = escapeHTML(data.category);

        showResult(resultBox, `
            <h3>♻ ${safeItem}</h3>
            <p><strong>Category:</strong> ${safeCategory}</p>
            <p><strong>Status:</strong> ${recyclableText}</p>
            <p><strong>Instructions:</strong>
                ${escapeHTML(data.instructions)}
            </p>
            <button class="text-button"
                onclick="prepareRecycle('${safeItem}','${safeCategory}')">
                Record this item ↗
            </button>
        `, false, true);

    } catch (error) {
        showResult(
            resultBox,
            "Could not connect to the EcoSort server.",
            true
        );
    }
}

function searchPreset(name) {
    document.getElementById("itemInput").value = name;
    searchItem();
}

document.getElementById("itemInput").addEventListener(
    "keydown",
    event => {
        if (event.key === "Enter") {
            searchItem();
        }
    }
);

function prepareRecycle(item, category) {
    aiPrediction = null;

    document.getElementById("recycleItem").value = item;
    document.getElementById("recycleCategory").value = category;
    document.getElementById("recycleConfirm").checked = false;

    showSection("recycle");
}

/* RESULT RENDERING */

function showResult(
    element,
    content,
    isError = false,
    isHTML = false
) {
    element.classList.remove("hidden");
    element.classList.toggle("error", isError);

    if (isHTML) {
        element.innerHTML = content;
    } else {
        element.textContent = content;
    }
}

/* RECYCLING SUBMISSION */

async function submitRecycle() {
    const item =
        document.getElementById("recycleItem").value.trim();

    const category =
        document.getElementById("recycleCategory").value;

    const confirmed =
        document.getElementById("recycleConfirm").checked;

    const resultBox =
        document.getElementById("recycleResult");

    if (!item || !category) {
        showResult(
            resultBox,
            "Please enter the item and choose its category.",
            true
        );
        return;
    }

    if (!confirmed) {
        showResult(
            resultBox,
            "Please confirm your recycling submission first.",
            true
        );
        return;
    }

    const button =
        document.querySelector("#recycle .full-button");

    button.disabled = true;
    button.textContent = "Recording...";

    try {
        const response = await fetch("/recycle", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                item,
                category,
                confirmed: true
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            showResult(
                resultBox,
                data.message || "Submission failed.",
                true
            );
            return;
        }

        aiPrediction = null;

        showResult(
            resultBox,
            `🌱 Recycling recorded! You earned ${data.points_earned} points. Your total is ${data.total_points} points.`
        );

        document.getElementById("recycleConfirm").checked = false;

        await loadDashboard();

    } catch (error) {
        console.error(error);

        showResult(
            resultBox,
            "Could not connect to the server.",
            true
        );

    } finally {
        button.disabled = false;
        button.textContent = "Confirm recycling & earn ✦";
    }
}

/* BADGES */

function renderBadges(badges) {
    const container = document.getElementById("badgeGrid");
    const entries = Object.entries(badges);

    const unlockedCount =
        entries.filter(([_, badge]) => badge.unlocked).length;

    document.getElementById("badgeProgress").textContent =
        unlockedCount;

    if (!entries.length) {
        container.innerHTML =
            '<div class="empty-state">Badge collection unavailable.</div>';
        return;
    }

    container.innerHTML = entries.map(([name, badge]) => {
        const unlocked = badge.unlocked;
        const emoji = badge.emoji || badgeInfo[name] || "🏅";

        return `
            <div class="badge-card ${unlocked ? "" : "locked"}">
                <div class="badge-emoji">
                    ${escapeHTML(emoji)}
                </div>

                <h3>${escapeHTML(name)}</h3>

                <p>
                    ${Number(badge.points_required) || 0}
                    ECO Points required
                </p>

                <span class="rarity">
                    ${escapeHTML(badge.rarity || "Badge")}
                </span>

                <p>
                    ${unlocked
                        ? "✓ Unlocked" +
                          (badge.earned_date
                            ? " · " + escapeHTML(badge.earned_date)
                            : "")
                        : "🔒 Keep recycling to unlock"}
                </p>
            </div>
        `;
    }).join("");
}

/* HISTORY */

function renderHistory(history) {
    const container = document.getElementById("historyList");
    const reversed = [...(history || [])].reverse();

    if (!reversed.length) {
        container.innerHTML =
            '<div class="empty-state">No history yet. Recycled items will appear here.</div>';
        return;
    }

    container.innerHTML = reversed.map(entry => `
        <div class="history-entry">
            <div class="history-symbol">♻</div>

            <div>
                <strong>${escapeHTML(entry.item)}</strong>
                <p>
                    ${escapeHTML(entry.category)}
                    · ${escapeHTML(entry.date)}
                </p>
            </div>

            <div class="history-points">
                +${Number(entry.points) || 0} ✦
            </div>
        </div>
    `).join("");
}

/* ECO FACTS */

async function refreshFact() {
    try {
        const data = await getJSON("/eco-fact");

        document.getElementById("ecoFact").textContent =
            data.fact;

    } catch {
        document.getElementById("ecoFact").textContent =
            "Small everyday choices can help reduce waste.";
    }
}

/* AI IMAGE RECOGNITION */

const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const recognizeButton = document.getElementById("recognizeButton");
const aiResult = document.getElementById("aiResult");

/* Select image */

imageInput.addEventListener("change", event => {
    const file = event.target.files[0];

    selectedImage = null;
    aiPrediction = null;

    recognizeButton.disabled = true;
    aiResult.classList.add("hidden");

    if (!file) {
        return;
    }

    if (!file.type.startsWith("image/")) {
        showResult(
            aiResult,
            "Please select an image file.",
            true
        );
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        showResult(
            aiResult,
            "Please choose an image smaller than 5 MB.",
            true
        );

        imageInput.value = "";
        return;
    }

    selectedImage = file;

    const reader = new FileReader();

    reader.onload = () => {
        imagePreview.src = reader.result;
        imagePreview.classList.remove("hidden");
        recognizeButton.disabled = false;
    };

    reader.readAsDataURL(file);
});

/* Send image to Python AI */

async function recognizeImage() {
    if (!selectedImage) {
        showResult(
            aiResult,
            "Choose an image first.",
            true
        );
        return;
    }

    recognizeButton.disabled = true;
    recognizeButton.textContent = "Analyzing...";

    showResult(
        aiResult,
        "EcoSort AI is analyzing your image. Please wait..."
    );

    try {
        const formData = new FormData();

        formData.append("image", selectedImage);

        const response = await fetch("/recognize-image", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            showResult(
                aiResult,
                data.error || data.message ||
                "The AI could not recognize this image.",
                true
            );
            return;
        }

        aiPrediction = data;

        const prediction =
            escapeHTML(data.prediction || "Unknown");

        const category =
            escapeHTML(data.category || "Unknown");

        const confidence =
            Number(data.confidence) || 0;

        const instructions =
            escapeHTML(data.instructions || "Check local recycling guidance.");

        showResult(aiResult, `
            <h3>✧ AI prediction</h3>

            <p>
                <strong>Recognized as:</strong>
                ${prediction}
            </p>

            <p>
                <strong>Category:</strong>
                ${category}
            </p>

            <p>
                <strong>Model confidence:</strong>
                ${confidence}%
            </p>

            <p>
                <strong>Instructions:</strong>
                ${instructions}
            </p>

            <p class="notice">
                AI predictions can be wrong. Please check the item
                yourself before deciding how to dispose of it.
            </p>

            <button class="primary-button"
                onclick="useAIPrediction()">
                Use this suggestion ↗
            </button>
        `, false, true);

    } catch (error) {
        console.error("AI recognition error:", error);

        showResult(
            aiResult,
            "Could not connect to the AI server. Check that Flask is running.",
            true
        );

    } finally {
        recognizeButton.disabled = false;
        recognizeButton.textContent = "Analyze image ✧";
    }
}

/* Use AI result in recycling form */

function useAIPrediction() {
    if (!aiPrediction) {
        showResult(
            aiResult,
            "Please analyze an image first.",
            true
        );
        return;
    }

    document.getElementById("recycleItem").value =
        aiPrediction.prediction;

    document.getElementById("recycleCategory").value =
        aiPrediction.category;

    document.getElementById("recycleConfirm").checked = false;

    showSection("recycle");

    const resultBox =
        document.getElementById("recycleResult");

    showResult(
        resultBox,
        "AI suggestion added. Check the item and category, then confirm your submission."
    );
}

/* START */

window.addEventListener("DOMContentLoaded", async () => {
    await loadDashboard();
});

/* ACCOUNT NAVIGATION */

(async function addAccountLinks() {
    try {
        const response = await fetch("/dashboard");

        if (response.status === 401) {
            location.href = "/auth";
            return;
        }

        const right = document.querySelector(".topbar-right");

        if (right) {
            const links = document.createElement("div");

            links.style.cssText =
                "display:flex;gap:10px;align-items:center;flex-wrap:wrap";

            links.innerHTML = `
                <a href="/profile"
                    style="color:#176b4d;font-weight:700;text-decoration:none">
                    Profile
                </a>

                <a href="/leaderboard"
                    style="color:#176b4d;font-weight:700;text-decoration:none">
                    Leaderboard
                </a>

                <form action="/logout" method="post" style="margin:0">
                    <button
                        style="border:0;border-radius:9px;padding:9px 12px;background:#eaf5ee;color:#176b4d;cursor:pointer">
                        Logout
                    </button>
                </form>
            `;

            right.appendChild(links);
        }

    } catch (error) {
        console.error("Account navigation error:", error);
    }
})();