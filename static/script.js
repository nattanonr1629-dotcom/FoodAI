
"use strict";

// ==================================
// FOOD RECIPE AI - MAIN JAVASCRIPT
// ==================================

// เชื่อมต่อกับ HTML
const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const analyzeButton = document.getElementById("analyzeButton");
const loading = document.getElementById("loading");
const result = document.getElementById("result");

const historyList = document.getElementById("historyList");
const historyStatus = document.getElementById("historyStatus");
const clearHistoryButton = document.getElementById("clearHistoryButton");
const historyRecipeViewer = document.getElementById("historyRecipeViewer");

// ช่องค้นหาสูตรอาหารโดยไม่ต้องวิเคราะห์ภาพ
const manualRecipeButton = document.getElementById("manualRecipeButton");
const manualDishNameInput = document.getElementById("manualDishNameInput");

// ตั้งค่าประวัติ
const HISTORY_KEY = "foodRecipeAI_history_v1";
const MAX_HISTORY = 20;

let currentImageURL = null;
let currentAnalysisText = "";
let isAnalyzing = false;
let isSearchingRecipe = false;

// ==================================
// ฟังก์ชันช่วยเหลือ
// ==================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, function (char) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[char];
    });
}

function showMessage(message, type = "error") {
    if (!result) return;

    result.innerHTML = `
        <div class="ai-result">
            <p>${type === "error" ? "⚠️" : "ℹ️"} ${escapeHTML(message)}</p>
        </div>
    `;
}

function getRecipeHistory() {
    try {
        const saved = localStorage.getItem(HISTORY_KEY);
        const history = saved ? JSON.parse(saved) : [];

        return Array.isArray(history) ? history : [];
    } catch (error) {
        console.error("อ่านประวัติไม่สำเร็จ:", error);
        return [];
    }
}

function showHistoryStatus(message) {
    if (historyStatus) {
        historyStatus.textContent = message;
    }
}

function saveRecipeHistory(item) {
    const history = getRecipeHistory();

    const filtered = history.filter(
        oldItem => oldItem.dish_name !== item.dish_name
    );

    filtered.unshift(item);

    try {
        localStorage.setItem(
            HISTORY_KEY,
            JSON.stringify(filtered.slice(0, MAX_HISTORY))
        );
    } catch (error) {
        console.error("บันทึกประวัติไม่สำเร็จ:", error);
        showHistoryStatus("ไม่สามารถบันทึกประวัติในอุปกรณ์นี้ได้");
    }

    renderRecipeHistory();
}

// ==================================
// แสดงข้อความสูตรอาหาร
// ==================================

function formatRecipeText(text) {
    return String(text || "")
        .split("\n")
        .map(line => {
            const safeLine = escapeHTML(line.trim());

            if (!safeLine) return "<br>";

            if (
                safeLine === "วิธีทำ" ||
                safeLine === "วัตถุดิบ (สำหรับ 1 จาน)" ||
                safeLine.includes("คุณค่าทางโภชนาการ") ||
                safeLine === "INGREDIENTS (1 serving)" ||
                safeLine === "COOKING STEPS" ||
                safeLine.includes("ESTIMATED NUTRITION")
            ) {
                return `<h4 class="recipe-heading-line">${safeLine}</h4>`;
            }

            if (/^\d+\./.test(safeLine) || safeLine.startsWith("- ")) {
                return `<p class="recipe-line">${safeLine}</p>`;
            }

            return `<p>${safeLine}</p>`;
        })
        .join("");
}

// ==================================
// แสดงประวัติการค้นหา
// ==================================

function renderRecipeHistory() {
    if (!historyList) return;

    const history = getRecipeHistory();

    if (history.length === 0) {
        historyList.innerHTML = `
            <div class="history-empty">
                <span>📖</span>
                <p>ยังไม่มีประวัติการค้นหา</p>
                <small>เมื่อค้นหาสูตรอาหารสำเร็จ ประวัติจะแสดงที่นี่</small>
            </div>
        `;
        return;
    }

    historyList.innerHTML = history.map((item, index) => `
        <div class="history-item">
            <div class="history-info">
                <strong>${escapeHTML(item.dish_name)}</strong>
                <small>${escapeHTML(item.date || "")}</small>
            </div>

            <div class="history-actions">
                <button type="button"
                    data-action="view"
                    data-index="${index}">
                    📖 ดูสูตร
                </button>

                <button type="button"
                    data-action="delete"
                    data-index="${index}">
                    🗑️ ลบ
                </button>
            </div>
        </div>
    `).join("");
}

function showHistoryRecipe(index) {
    const history = getRecipeHistory();
    const item = history[index];

    if (!item || !historyRecipeViewer) return;

    historyRecipeViewer.innerHTML = `
        <div class="history-recipe-viewer">
            <h3>🍽️ สูตรอาหาร: ${escapeHTML(item.dish_name)}</h3>

            <div class="recipe-card">
                <h4>🇹🇭 สูตรอาหารและโภชนาการภาษาไทย</h4>
                <div class="recipe-text">
                    ${formatRecipeText(item.recipe)}
                </div>
            </div>

            <div class="recipe-card">
                <h4>🇬🇧 English Recipe and Nutrition</h4>
                <div class="recipe-text">
                    ${formatRecipeText(item.english)}
                </div>
            </div>
        </div>
    `;

    historyRecipeViewer.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function deleteHistoryItem(index) {
    const history = getRecipeHistory();

    if (!history[index]) return;

    history.splice(index, 1);

    try {
        localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
    } catch (error) {
        console.error("ลบประวัติไม่สำเร็จ:", error);
        showHistoryStatus("ไม่สามารถแก้ไขประวัติได้");
        return;
    }

    renderRecipeHistory();

    if (historyRecipeViewer) {
        historyRecipeViewer.innerHTML = "";
    }

    showHistoryStatus("ลบประวัติเรียบร้อยแล้ว");
}

function clearAllHistory() {
    if (!confirm("ต้องการล้างประวัติการค้นหาทั้งหมดหรือไม่?")) {
        return;
    }

    localStorage.removeItem(HISTORY_KEY);

    if (historyRecipeViewer) {
        historyRecipeViewer.innerHTML = "";
    }

    renderRecipeHistory();
    showHistoryStatus("ล้างประวัติทั้งหมดแล้ว");
}

if (historyList) {
    historyList.addEventListener("click", function (event) {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const index = Number(button.dataset.index);
        const action = button.dataset.action;

        if (action === "view") {
            showHistoryRecipe(index);
        }

        if (action === "delete") {
            deleteHistoryItem(index);
        }
    });
}

if (clearHistoryButton) {
    clearHistoryButton.addEventListener("click", clearAllHistory);
}

// ==================================
// แสดงตัวอย่างรูปภาพ
// ==================================

if (imageInput) {
    imageInput.addEventListener("change", function () {
        const file = imageInput.files[0];

        if (currentImageURL) {
            URL.revokeObjectURL(currentImageURL);
            currentImageURL = null;
        }

        currentAnalysisText = "";

        if (result) result.innerHTML = "";
        if (historyRecipeViewer) historyRecipeViewer.innerHTML = "";
        if (loading) loading.classList.add("hidden");

        if (!file) {
            if (imagePreview) {
                imagePreview.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-icon">🍽️</div>
                        <p>ยังไม่ได้เลือกรูปอาหาร</p>
                    </div>
                `;
            }
            return;
        }

        if (!file.type.startsWith("image/")) {
            alert("กรุณาเลือกไฟล์รูปภาพเท่านั้น");
            imageInput.value = "";

            if (imagePreview) {
                imagePreview.innerHTML = "<p>กรุณาเลือกรูปภาพใหม่</p>";
            }
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            alert("รูปภาพต้องมีขนาดไม่เกิน 10 MB");
            imageInput.value = "";

            if (imagePreview) {
                imagePreview.innerHTML = "<p>กรุณาเลือกรูปภาพใหม่</p>";
            }
            return;
        }

        currentImageURL = URL.createObjectURL(file);

        if (imagePreview) {
            imagePreview.innerHTML = `
                <img src="${currentImageURL}" alt="รูปอาหารที่เลือก">
            `;
        }

        if (result) {
            result.innerHTML = `
                <div class="ai-result">
                    <h3>✅ พร้อมวิเคราะห์อาหาร</h3>
                    <p>เลือกรูปภาพเรียบร้อยแล้ว</p>
                    <p>กดปุ่มวิเคราะห์อาหารเพื่อเริ่มต้น</p>
                </div>
            `;
        }
    });
}

// ==================================
// วิเคราะห์อาหารด้วย AI
// ==================================

async function analyzeFood() {
    if (isAnalyzing) return;

    if (!imageInput || !imageInput.files.length) {
        alert("กรุณาเลือกรูปอาหารก่อน");
        return;
    }

    const file = imageInput.files[0];

    if (!file.type.startsWith("image/")) {
        alert("กรุณาเลือกไฟล์รูปภาพเท่านั้น");
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        alert("รูปภาพต้องมีขนาดไม่เกิน 10 MB");
        return;
    }

    isAnalyzing = true;
    currentAnalysisText = "";

    if (analyzeButton) analyzeButton.disabled = true;
    if (loading) loading.classList.remove("hidden");
    if (result) result.innerHTML = "";

    const formData = new FormData();
    formData.append("image", file);

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "ไม่สามารถวิเคราะห์ภาพได้");
        }

        currentAnalysisText = String(
            data.analysis_text || data.result || ""
        );

        if (result) {
            result.innerHTML = `
                <div class="ai-result">
                    <h3>🔍 สิ่งที่ AI มองเห็น</h3>
                    <div class="analysis-text">
                        ${formatRecipeText(data.result)}
                    </div>

                    <div class="confirm-dish">
                        <h3>🍽️ ยืนยันชื่อเมนูอาหาร</h3>
                        <p>กรอกชื่อเมนูเพื่อค้นหาสูตรอาหาร</p>

                        <input
                            type="text"
                            id="dishNameInput"
                            placeholder="เช่น ข้าวกะเพราหมูสับไข่ดาว"
                            maxlength="100"
                        >

                        <button type="button" id="confirmDishButton">
                            🍳 ยืนยันชื่อเมนูและค้นหาสูตร
                        </button>

                        <div id="recipeResult"></div>
                    </div>
                </div>
            `;

            const confirmButton =
                document.getElementById("confirmDishButton");

            const dishNameInput =
                document.getElementById("dishNameInput");

            if (confirmButton) {
                confirmButton.addEventListener("click", function () {
                    createRecipe();
                });
            }

            if (dishNameInput) {
                dishNameInput.addEventListener("keydown", function (event) {
                    if (event.key === "Enter") {
                        createRecipe();
                    }
                });
            }
        }

    } catch (error) {
        console.error("Analyze Error:", error);
        showMessage(error.message || "เกิดข้อผิดพลาดในการวิเคราะห์");
    } finally {
        isAnalyzing = false;

        if (analyzeButton) analyzeButton.disabled = false;
        if (loading) loading.classList.add("hidden");
    }
}

if (analyzeButton) {
    analyzeButton.addEventListener("click", analyzeFood);
}

// ==================================
// ค้นหาสูตรอาหาร
// ==================================

async function createRecipe(
    inputId = "dishNameInput",
    buttonId = "confirmDishButton",
    resultId = "recipeResult"
) {
    if (isSearchingRecipe) return;

    const dishNameInput = document.getElementById(inputId);
    const confirmButton = document.getElementById(buttonId);
    const recipeResult = document.getElementById(resultId);

    if (!dishNameInput || !recipeResult) return;

    const dishName = dishNameInput.value.trim();

    if (!dishName) {
        alert("กรุณากรอกชื่อเมนูอาหาร");
        dishNameInput.focus();
        return;
    }

    isSearchingRecipe = true;

    if (confirmButton) {
        confirmButton.disabled = true;
    }

    recipeResult.innerHTML = "<p>⏳ กำลังค้นหาสูตรอาหาร...</p>";

    try {
        const response = await fetch("/recipe", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                dish_name: dishName,
                analysis_text: currentAnalysisText
            })
        });

        const data = await response.json();

        console.log("RECIPE WARNING:", data.warning);
        console.log("RECIPE RESPONSE:", data);

        if (!response.ok || !data.success) {
            throw new Error(data.error || "ไม่พบสูตรอาหาร");
        }

        const warningText = String(data.warning || "").trim();

        const warningHTML = warningText
            ? `
                <div class="recipe-warning" role="alert">
                    <p>⚠️ ${escapeHTML(warningText)}</p>
                </div>
            `
            : "";

        recipeResult.innerHTML = `
            ${warningHTML}

            <div class="recipe-card">
                <h3>🇹🇭 สูตรอาหาร: ${escapeHTML(data.dish_name)}</h3>
                <div class="recipe-text">
                    ${formatRecipeText(data.recipe)}
                </div>
            </div>

            <div class="recipe-card">
                <h3>🇬🇧 English Recipe and Nutrition</h3>
                <div class="recipe-text">
                    ${formatRecipeText(data.english)}
                </div>
            </div>
        `;

        saveRecipeHistory({
            dish_name: data.dish_name,
            recipe: data.recipe,
            english: data.english,
            date: new Date().toLocaleString("th-TH")
        });

        showHistoryStatus("บันทึกประวัติการค้นหาแล้ว");

    } catch (error) {
        console.error("Recipe Error:", error);

        recipeResult.innerHTML = `
            <div class="ai-result">
                <p>⚠️ ${escapeHTML(error.message)}</p>
            </div>
        `;
    } finally {
        isSearchingRecipe = false;

        if (confirmButton) {
            confirmButton.disabled = false;
        }
    }
}

// ==================================
// ค้นหาสูตรอาหารโดยไม่ต้องวิเคราะห์ภาพ
// ==================================

if (manualRecipeButton) {
    manualRecipeButton.addEventListener("click", function () {
        createRecipe(
            "manualDishNameInput",
            "manualRecipeButton",
            "manualRecipeResult"
        );
    });
}

if (manualDishNameInput) {
    manualDishNameInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            createRecipe(
                "manualDishNameInput",
                "manualRecipeButton",
                "manualRecipeResult"
            );
        }
    });
}

// ==================================
// เริ่มต้นระบบ
// ==================================

renderRecipeHistory();

console.log("Food Recipe AI JavaScript loaded successfully");
