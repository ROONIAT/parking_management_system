document.addEventListener("DOMContentLoaded", () => {
    const body = document.body;
    const toggleBtn = document.querySelector(".sidebar-toggle");
    const overlay = document.querySelector(".sidebar-overlay");

    if (!toggleBtn) return;

    if (localStorage.getItem("sidebarCollapsed") === "true") {
        body.classList.add("sidebar-collapsed");
    }

    function saveState() {
        localStorage.setItem("sidebarCollapsed", body.classList.contains("sidebar-collapsed"));
    }

    toggleBtn.addEventListener("click", () => {
        body.classList.toggle("sidebar-collapsed");
        saveState();
    });

    if (overlay) {
        overlay.addEventListener("click", () => {
            if (!body.classList.contains("sidebar-collapsed")) {
                body.classList.add("sidebar-collapsed");
                saveState();
            }
        });
    }

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !body.classList.contains("sidebar-collapsed")) {
            body.classList.add("sidebar-collapsed");
            saveState();
        }
    });
});