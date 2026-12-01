// Скрипти панелі керування: вікно редагування, пошук у таблиці, підтвердження видалення.
(function () {
  var modal = document.getElementById("editModal");
  var form = document.getElementById("editForm");

  function openEdit(button) {
    var values = JSON.parse(button.dataset.values);
    document.getElementById("edit_object_id").value = button.dataset.id;
    Object.keys(values).forEach(function (name) {
      var input = form.elements["edit-" + name];
      if (!input) return;
      if (input.type === "checkbox") { input.checked = !!values[name]; }
      else { input.value = values[name] === null ? "" : values[name]; }
    });
    modal.classList.add("active");
    var first = form.querySelector(".input");
    if (first) first.focus();
  }
  function closeModal() { modal.classList.remove("active"); }

  document.addEventListener("click", function (e) {
    var edit = e.target.closest("[data-edit]");
    if (edit && modal) { openEdit(edit); return; }
    if (modal && (e.target.closest("[data-close]") || e.target === modal)) closeModal();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && modal) closeModal(); });

  // Підтвердження перед видаленням
  document.addEventListener("submit", function (e) {
    var text = e.target.dataset.confirm;
    if (text && !window.confirm(text)) e.preventDefault();
  });

  // Пошук по рядках таблиці
  document.querySelectorAll("[data-filter]").forEach(function (box) {
    var rows = document.querySelectorAll(box.dataset.filter + " tbody tr");
    box.addEventListener("input", function () {
      var q = box.value.toLowerCase();
      rows.forEach(function (row) {
        if (row.querySelector(".empty-state")) return;
        row.style.display = row.textContent.toLowerCase().indexOf(q) === -1 ? "none" : "";
      });
    });
  });
})();
