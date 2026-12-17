document.documentElement.classList.add("js-enabled");

document.addEventListener("DOMContentLoaded", () => {
  const fillDemoBtn = document.getElementById("fillDemoReader");
  if (fillDemoBtn) {
    fillDemoBtn.addEventListener("click", () => {
      const emailInput = document.getElementById("loginEmail");
      const passwordInput = document.getElementById("loginPassword");
      if (emailInput && passwordInput) {
        emailInput.value = "reader@booknest.local";
        passwordInput.value = "Booknest123!";
      }
    });
  }

  const listSelect = document.getElementById("readingListSelect");
  const listForm = document.getElementById("addToListForm");
  if (listSelect && listForm) {
    const updateAction = () => {
      const base = listSelect.dataset.baseAction || "";
      listForm.action = base.replace("/0/books", `/${listSelect.value}/books`);
    };
    listSelect.addEventListener("change", updateAction);
    updateAction();
  }
});
