document.addEventListener("DOMContentLoaded", () => {
    const body = document.body;
    const toggleBtn = document.querySelector(".sidebar-toggle");

    if (!toggleBtn) return;

    toggleBtn.addEventListener("click", () => {
        body.classList.toggle("sidebar-collapsed");
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !body.classList.contains("sidebar-collapsed")) {
            body.classList.add("sidebar-collapsed");
        }
    });
});
