(() => {
  const STORAGE_KEY = "parking_spots_v1";
  const PAGE_SIZE = 50; 
  let currentPage = 1;
  let spots = [];
  let selectedId = null;

  const gridEl = document.getElementById("spotsGrid");
  const infoEl = document.getElementById("selectedInfo");

  const btnAddSpot = document.getElementById("btnAddSpot");
  const btnReset = document.getElementById("btnReset");
  const btnToggleStatus = document.getElementById("btnToggleStatus");
  const btnDeleteSpot = document.getElementById("btnDeleteSpot");

  const filterStatus = document.getElementById("filterStatus");
  const filterAllowed = document.getElementById("filterAllowed");

  const modalBackdrop = document.getElementById("modalBackdrop");
  const modalAdd = document.getElementById("modalAdd");
  const modalClose = document.getElementById("modalClose");
  const modalCancel = document.getElementById("modalCancel");
  const modalSave = document.getElementById("modalSave");

  const inputNumber = document.getElementById("spotNumber");
  const inputAllowed = document.getElementById("spotAllowed");
  const inputStatus = document.getElementById("spotStatus");

  // Pagination elements
  const pageInfoEl = document.getElementById("pageInfo");
  const btnPrevPage = document.getElementById("btnPrevPage");
  const btnNextPage = document.getElementById("btnNextPage");

 

  function seedDemo() {
    const demo = [];
    for (let i = 1; i <= 250; i++) {
      demo.push({
        id: crypto.randomUUID(),
        number: i,
        status: (i % 7 === 0) ? "occupied" : "empty",
        allowed: (i % 5 === 0) ? "motor" : "car",
      });
    }
    return demo;
  }

  function load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        spots = seedDemo();
        save();
        return;
      }
      spots = JSON.parse(raw) || [];
    } catch (e) {
      spots = seedDemo();
      save();
    }
  }

  function save() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(spots));
  }

  function openModal() {
    modalBackdrop.classList.remove("hidden");
    modalAdd.classList.remove("hidden");
    inputNumber.value = "";
    inputAllowed.value = "car";
    inputStatus.value = "empty";
    inputNumber.focus();
  }

  function closeModal() {
    modalBackdrop.classList.add("hidden");
    modalAdd.classList.add("hidden");
  }

  function getFilteredSpots() {
    const s = filterStatus.value;
    const a = filterAllowed.value;

    return spots
      .slice()
      .sort((x, y) => x.number - y.number)
      .filter(sp => (s === "all" ? true : sp.status === s))
      .filter(sp => (a === "all" ? true : sp.allowed === a));
  }

  // Pagination functions
  function getTotalPages(filteredCount) {
    return Math.max(1, Math.ceil(filteredCount / PAGE_SIZE));
  }

  function clampPage(page, totalPages) {
    return Math.min(Math.max(1, page), totalPages);
  }


  function render() {
    const listAll = getFilteredSpots();

    const totalPages = getTotalPages(listAll.length);
    currentPage = clampPage(currentPage, totalPages);

    const start = (currentPage - 1) * PAGE_SIZE;
    const pageItems = listAll.slice(start, start + PAGE_SIZE);

    gridEl.innerHTML = "";
    pageItems.forEach(sp => {
      const card = document.createElement("div");
      card.className = `spot-card ${sp.status} ${selectedId === sp.id ? "selected" : ""}`;
      card.setAttribute("data-id", sp.id);
      card.setAttribute("role", "button");
      card.setAttribute("tabindex", "0");
      card.innerHTML = `
        <div class="spot-number">${sp.number}</div>
        <div class="spot-badges">
          <span class="badge ${sp.allowed}">${sp.allowed === "car" ? "ماشین" : "موتور"}</span>
        </div>
      `;

      card.addEventListener("click", () => selectSpot(sp.id));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") selectSpot(sp.id);
      });

      gridEl.appendChild(card);
    });

    if (pageInfoEl && btnPrevPage && btnNextPage) {
      pageInfoEl.textContent = `صفحه ${currentPage} از ${totalPages} (نمایش ${PAGE_SIZE} جایگاه)`;
      btnPrevPage.disabled = currentPage <= 1;
      btnNextPage.disabled = currentPage >= totalPages;
    }

    renderSelectedPanel();
  }

  function selectSpot(id) {
    selectedId = id;
    render();
  }

  function getSelectedSpot() {
    return spots.find(s => s.id === selectedId) || null;
  }

  function renderSelectedPanel() {
    const sp = getSelectedSpot();

    if (!sp) {
      infoEl.innerHTML = `<p class="hint">روی یک جایگاه کلیک کن.</p>`;
      btnToggleStatus.disabled = true;
      btnDeleteSpot.disabled = true;
      return;
    }

    btnToggleStatus.disabled = false;
    btnDeleteSpot.disabled = false;

    infoEl.innerHTML = `
      <div style="display:grid; gap:8px;">
        <div><strong>شماره:</strong> ${sp.number}</div>
        <div><strong>وضعیت:</strong> ${sp.status === "empty" ? "خالی" : "پر"}</div>
        <div><strong>نوع مجاز:</strong> ${sp.allowed === "car" ? "ماشین" : "موتور"}</div>
      </div>
    `;
  }

  function addSpot({ number, allowed, status }) {
    if (!Number.isFinite(number) || number <= 0) {
      alert("شماره جایگاه معتبر نیست.");
      return;
    }
    if (spots.some(s => s.number === number)) {
      alert("این شماره جایگاه قبلاً ثبت شده است.");
      return;
    }

    spots.push({
      id: crypto.randomUUID(),
      number,
      allowed,
      status,
    });

    save();
    currentPage = 1;
    render();
  }

  function deleteSelected() {
    const sp = getSelectedSpot();
    if (!sp) return;

    const ok = confirm(`جایگاه شماره ${sp.number} حذف شود؟`);
    if (!ok) return;

    spots = spots.filter(s => s.id !== sp.id);
    selectedId = null;
    save();
    render();
  }

  function toggleSelectedStatus() {
    const sp = getSelectedSpot();
    if (!sp) return;

    sp.status = (sp.status === "empty") ? "occupied" : "empty";
    save();
    render();
  }

  // Events
  btnAddSpot.addEventListener("click", openModal);
  btnReset.addEventListener("click", () => {
    const ok = confirm("دمو ریست شود؟");
    if (!ok) return;
    spots = seedDemo();
    selectedId = null;
    currentPage = 1; 
    save();
    render();
  });

  modalClose.addEventListener("click", closeModal);
  modalCancel.addEventListener("click", closeModal);
  modalBackdrop.addEventListener("click", closeModal);

  modalSave.addEventListener("click", () => {
    const number = Number(inputNumber.value);
    const allowed = inputAllowed.value;   
    const status = inputStatus.value;    
    addSpot({ number, allowed, status });
    closeModal();
  });

  btnDeleteSpot.addEventListener("click", deleteSelected);
  btnToggleStatus.addEventListener("click", toggleSelectedStatus);

  filterStatus.addEventListener("change", () => {
    currentPage = 1;
    render();
  });
  filterAllowed.addEventListener("change", () => {
    currentPage = 1;
    render();
  });

  btnPrevPage?.addEventListener("click", () => {
    currentPage = Math.max(1, currentPage - 1);
    render();
  });

  btnNextPage?.addEventListener("click", () => {
    currentPage = currentPage + 1; // No need to clamp here, render() does it
    render();
  });

  load();
  render();
})();
