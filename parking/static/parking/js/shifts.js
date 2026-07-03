function openAddForm(){
    document.getElementById("shiftFormCard").style.display="block"
    document.getElementById("formTitle").innerText="افزودن شیفت"
    document.getElementById("shift_id").value=""
}
function editShift(id, operator, start, end){

    openAddForm()

    document.getElementById("formTitle").innerText="ویرایش شیفت"

    document.getElementById("shift_id").value=id
    document.getElementById("id_operator").value=operator
    document.getElementById("id_start_time").value=start
    document.getElementById("id_end_time").value=end

    window.scrollTo({top:0,behavior:"smooth"})
}

let allRows = [];
let filteredRows = [];
let currentPage = 1;
const rowsPerPage = 5;

const searchInput = document.getElementById("searchInput");
const statusSelect = document.getElementById("statusSelect");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const paginationInfo = document.getElementById("paginationInfo");

function initPagination() {
    allRows = Array.from(document.querySelectorAll("#shiftsTableBody tr"));
    filterTable();
}

function filterTable() {
    const search = searchInput.value.toLowerCase().trim();
    const status = statusSelect.value;

    filteredRows = allRows.filter(row => {
        const name = row.children[1].innerText.toLowerCase();
        const rowStatus = row.dataset.status;

        const matchSearch = name.includes(search);
        const matchStatus = (status === "all" || status === rowStatus);

        return matchSearch && matchStatus;
    });

    currentPage = 1;
    renderPage();
}

function toFaDigits(num) {
    return num.toString().replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]);
}


function renderPage() {

    allRows.forEach(row => row.style.display = "none");

    const start = (currentPage - 1) * rowsPerPage;
    const end = start + rowsPerPage;
    const pageRows = filteredRows.slice(start, end);

    pageRows.forEach(row => row.style.display = "");

    const totalPages = Math.ceil(filteredRows.length / rowsPerPage) || 1;
    paginationInfo.innerText = `صفحه ${toFaDigits(currentPage)} از ${toFaDigits(totalPages)} | ${toFaDigits(filteredRows.length)} نتیجه`;


    prevBtn.disabled = currentPage === 1;
    nextBtn.disabled = currentPage >= totalPages;
}

searchInput.addEventListener("input", filterTable);
statusSelect.addEventListener("change", filterTable);

prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        renderPage();
    }
});

nextBtn.addEventListener("click", () => {
    const totalPages = Math.ceil(filteredRows.length / rowsPerPage);
    if (currentPage < totalPages) {
        currentPage++;
        renderPage();
    }
});

document.getElementById("resetBtn").addEventListener("click", function () {
    searchInput.value = "";
    statusSelect.value = "all";
    filterTable();
});

document.addEventListener("DOMContentLoaded", initPagination);

