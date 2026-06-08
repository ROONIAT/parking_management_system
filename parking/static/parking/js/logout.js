(function () {
    document.addEventListener("DOMContentLoaded", function () {
        const logoutLinks = document.querySelectorAll(".logout-link");

        if (!logoutLinks.length) {
            return;
        }

        let logoutUrl = null;

        const modal = document.createElement("div");
        modal.className = "logout-modal logout-modal-hidden";
        modal.innerHTML = `
            <div class="logout-modal-backdrop" data-logout-close="true"></div>

            <div class="logout-modal-box" role="dialog" aria-modal="true" aria-labelledby="logoutModalTitle">
                <div class="logout-modal-icon">
                    <i class="fas fa-sign-out-alt"></i>
                </div>

                <h3 class="logout-modal-title" id="logoutModalTitle">تأیید خروج</h3>

                <p class="logout-modal-text">
                    آیا مطمئن هستید که می‌خواهید از سامانه خارج شوید؟
                </p>

                <div class="logout-modal-actions">
                    <button type="button" class="logout-modal-cancel" data-logout-close="true">
                        انصراف
                    </button>

                    <button type="button" class="logout-modal-confirm">
                        بله، خارج شو
                    </button>
                </div>
            </div>
        `;

        document.body.appendChild(modal);

        const confirmBtn = modal.querySelector(".logout-modal-confirm");

        function openModal(url) {
            logoutUrl = url;
            modal.classList.remove("logout-modal-hidden");
            document.body.classList.add("logout-modal-open");
        }

        function closeModal() {
            logoutUrl = null;
            modal.classList.add("logout-modal-hidden");
            document.body.classList.remove("logout-modal-open");
        }

        logoutLinks.forEach(function (link) {
            link.addEventListener("click", function (event) {
                event.preventDefault();
                openModal(link.href);
            });
        });

        modal.addEventListener("click", function (event) {
            if (event.target.dataset.logoutClose === "true") {
                closeModal();
            }
        });

        confirmBtn.addEventListener("click", function () {
            if (logoutUrl) {
                window.location.href = logoutUrl;
            }
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && !modal.classList.contains("logout-modal-hidden")) {
                closeModal();
            }
        });
    });
})();
