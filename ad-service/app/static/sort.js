let draggedItem = null;

document.querySelectorAll("#sortable-list li").forEach(item => {

    item.addEventListener("dragstart", function () {
        draggedItem = this;
    });

    item.addEventListener("dragover", function (e) {
        e.preventDefault();
    });

    item.addEventListener("drop", function () {
        this.parentNode.insertBefore(draggedItem, this);
    });
});

function saveOrder() {

    const placement = new URLSearchParams(window.location.search).get("placement_type") || "leaderboard";

    const ids = Array.from(document.querySelectorAll("#sortable-list li"))
        .map(li => parseInt(li.dataset.id));

    fetch("/admin/save-sort", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            placement_type: placement,
            ordered_ids: ids
        })
    })
        .then(res => res.json())
        .then(data => {
            alert("Order saved successfully!");
        });
}
