
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + "=")) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

(() => {
    console.log("spots.js initialized");

    const PAGE_SIZE = 50;
    let currentPage = 1;
    let spots = [];
    let selectedId = null;

    
    const gridEl = document.getElementById("spotsGrid");
    const infoEl = document.getElementById("selectedInfo");
    const btnReset = document.getElementById("btnReset");
    const btnToggleStatus = document.getElementById("btnToggleStatus");
    const btnDeleteSpot = document.getElementById("btnDeleteSpot");
    const filterStatus = document.getElementById("filterStatus");
    const filterAllowed = document.getElementById("filterAllowed");
    const prevPageBtn = document.getElementById("btnPrevPage");
    const nextPageBtn = document.getElementById("btnNextPage");
    const pageNumInfo = document.getElementById("pageInfo");

    const btnAddSpot = document.getElementById("btnAddSpot");
    const modalAdd = document.getElementById("modalAdd");
    const modalBackdrop = document.getElementById("modalBackdrop");
    const modalClose = document.getElementById("modalClose");
    const modalCancel = document.getElementById("modalCancel");
    const modalSave = document.getElementById("modalSave");

    const inputSpotNumber = document.getElementById("spotNumber");
    const selectSpotAllowed = document.getElementById("spotAllowed");
    const selectSpotStatus = document.getElementById("spotStatus");


    async function load() {
        try {
            const response = await fetch('/api/spots/');
            if (!response.ok) throw new Error("Network error");
            const data = await response.json();
            
            spots = data.map(item => ({
                id: item.id,
                number: item.spot_number,
                isFree: item.is_free,
                allowed: item.allowed_type 
            }));
            render();
        } catch (error) {
            console.error("Load Error:", error);
            if (gridEl) gridEl.innerHTML = `<p class="error">خطا در دریافت لیست!</p>`;
        }
    }

    function render() {
        if (!gridEl) return;
        const s = filterStatus.value;
        const a = filterAllowed.value;

        const filtered = spots
            .filter(sp => {
                if (s === "all") return true;
                return s === "empty" ? sp.isFree : !sp.isFree;
            })
            .filter(sp => (a === "all" ? true : sp.allowed === a))
            .sort((x, y) => Number(x.number) - Number(y.number));

        const totalPages = Math.ceil(filtered.length / PAGE_SIZE) || 1;
        if (currentPage > totalPages) currentPage = totalPages;

        const start = (currentPage - 1) * PAGE_SIZE;
        const pageItems = filtered.slice(start, start + PAGE_SIZE);

        gridEl.innerHTML = "";
        pageItems.forEach(sp => {
            const div = document.createElement("div");
            div.className = `spot-card ${sp.isFree ? 'empty' : 'occupied'} ${selectedId === sp.id ? 'selected' : ''}`;
            div.innerHTML = `
                <span class="spot-number-text">${toFaDigits(sp.number)}</span>
                <div class="spot-badges">
                    <span class="badge ${sp.allowed}">${sp.allowed === 'car' ? 'ماشین' : 'موتور'}</span>
                </div>
            `;
            div.onclick = () => {
                selectedId = (selectedId === sp.id) ? null : sp.id;
                render();
            };
            gridEl.appendChild(div);
        });

        updateSelectionUI();
        pageNumInfo.textContent =
        `صفحه ${toFaDigits(currentPage)} از ${toFaDigits(totalPages)}`;
        prevPageBtn.disabled = (currentPage === 1);
        nextPageBtn.disabled = (currentPage === totalPages || totalPages === 0);
    }

    function updateSelectionUI() {
        if (!infoEl) return;
        const sp = spots.find(x => x.id === selectedId);
        if (sp) {
            infoEl.innerHTML = `
                <div class="selection-details">
                    <p>جایگاه: <strong>${toFaDigits(sp.number)}</strong></p>
                    <p>وضعیت: <strong>${sp.isFree ? 'خالی' : 'پر'}</strong></p>
                    <p>نوع: <strong>${sp.allowed === 'car' ? 'ماشین' : 'موتور'}</strong></p>
                </div>
            `;
            btnToggleStatus.disabled = false;
            btnDeleteSpot.disabled = false;
        } else {
            infoEl.innerHTML = '<p class="hint">روی یک جایگاه کلیک کنید.</p>';
            btnToggleStatus.disabled = true;
            btnDeleteSpot.disabled = true;
        }
    }

    
    function openModal() {
        modalAdd.classList.remove("hidden");
        modalBackdrop.classList.remove("hidden");
    }

    function closeModal() {
        modalAdd.classList.add("hidden");
        modalBackdrop.classList.add("hidden");
        inputSpotNumber.value = "";
    }

   
    async function saveSpot() {
        const num = inputSpotNumber.value.trim();
        const allowed = selectSpotAllowed.value;
        const status = selectSpotStatus.value;

        if (!num) return alert("شماره جایگاه الزامی است.");

        const payload = { number: num, allowed: allowed, status: status };

        try {
            const res = await fetch('/api/spots/add/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.ok && data.ok) {
                showMessage("جایگاه با موفقیت ثبت شد.", "success");

                closeModal();
                load();
            } else {
                showMessage(data.error || "ذخیره نشد.", "error");

            }
        } catch (e) {
           showMessage("خطای شبکه.", "error");
        }
    }

   
    async function toggleStatus() {
        if (!selectedId) return;
        const res = await fetch(`/api/spots/toggle/${selectedId}/`, {
            method: 'POST',
            headers: { 'X-CSRFToken': getCookie('csrftoken') }
        });
        if (res.ok) load();
    }

   
    async function deleteSpot() {
        if (!selectedId) return;
        
        const sp = spots.find(x => x.id === selectedId);

        const result = await Swal.fire({
        title: 'آیا مطمئن هستید؟',
        text: `جایگاه شماره ${sp ? toFaDigits(sp.number) : ''} برای همیشه حذف خواهد شد!`,
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#d33', 
        cancelButtonColor: '#3085d6',
        confirmButtonText: 'بله، حذف کن',
        cancelButtonText: 'انصراف'
        });

        if (!result.isConfirmed) return;


        try {
            const res = await fetch(`/api/spots/delete/${selectedId}/`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                }
            });
            const data = await res.json();
            if (res.ok && data.ok) {
                showMessage("جایگاه حذف شد.", "success");

                selectedId = null;
                load();
            } else {
               showMessage(data.error || "خطا در حذف.", "error");

            }
        } catch (e) {
            showMessage("خطای شبکه.", "error");

        }
    }

   
    btnAddSpot.onclick = openModal;
    modalClose.onclick = closeModal;
    modalCancel.onclick = closeModal;
    modalBackdrop.onclick = closeModal;
    modalSave.onclick = saveSpot;
    btnToggleStatus.onclick = toggleStatus;
    btnDeleteSpot.onclick = deleteSpot; 
    btnReset.onclick = () => {
        window.location.reload(); 
    };

   
    filterStatus.onchange = render;
    filterAllowed.onchange = render;
    prevPageBtn.onclick = () => { if(currentPage > 1) { currentPage--; render(); } };
    nextPageBtn.onclick = () => { currentPage++; render(); };

   
    load();
})();


function showMessage(text, type="info") {
    let wrapper = document.querySelector(".messages-wrapper");

    if (!wrapper) {
        wrapper = document.createElement("div");
        wrapper.className = "messages-wrapper";
        document.body.prepend(wrapper);
    }

    const box = document.createElement("div");
    box.className = "message-box message-" + type;

    const p = document.createElement("p");
    p.textContent = text;

    box.appendChild(p);
    wrapper.appendChild(box);

    setTimeout(() => {
        box.style.opacity = "0";
        setTimeout(() => box.remove(), 500);
    }, 4000);
}

function toFaDigits(value) {
    const faDigits = ['۰','۱','۲','۳','۴','۵','۶','۷','۸','۹'];

    return value.toString().replace(/\d/g, d => faDigits[d]);
}