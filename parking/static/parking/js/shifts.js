function openAddForm(){
    document.getElementById("shiftFormCard").style.display="block"
    document.getElementById("formTitle").innerText="افزودن شیفت"
    document.getElementById("shift_id").value=""
}

function closeForm(){
    document.getElementById("shiftFormCard").style.display = "none"
    document.getElementById("formTitle").innerText = "افزودن شیفت"
    document.getElementById("shift_id").value = ""
    document.getElementById("shiftForm").reset()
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



const searchInput=document.getElementById("searchInput")
const statusSelect=document.getElementById("statusSelect")
const rows=document.querySelectorAll("#shiftsTableBody tr")

function filterTable(){

    const search=searchInput.value.toLowerCase()
    const status=statusSelect.value

    rows.forEach(row=>{

        const name=row.children[1].innerText.toLowerCase()
        const rowStatus=row.dataset.status

        const matchSearch=name.includes(search)
        const matchStatus=(status==="all" || status===rowStatus)

        if(matchSearch && matchStatus){
            row.style.display=""
        }else{
            row.style.display="none"
        }

    })

}

searchInput.addEventListener("input",filterTable)
statusSelect.addEventListener("change",filterTable)

document.getElementById("resetBtn").addEventListener("click",function(){
    searchInput.value=""
    statusSelect.value="all"
    filterTable()
})
