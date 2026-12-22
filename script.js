document.addEventListener("DOMContentLoaded", function () {

    // Logout confirmation
    document.querySelectorAll(".logout-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!confirm("Are you sure you want to logout?")) {
                event.preventDefault();
            }
        });
    });

    // Expense validation
    const expenseForm = document.getElementById("expenseForm");

    if (expenseForm) {
        expenseForm.addEventListener("submit", function (event) {
            const amount = Number(document.getElementById("amount").value);
            const title = document.getElementById("title").value.trim();

            if (!title || !Number.isFinite(amount) || amount <= 0) {
                event.preventDefault();
                alert("Please enter valid expense details.");
            }
        });
    }

    // Budget validation
    const budgetForm = document.getElementById("budgetForm");

    if (budgetForm) {
        budgetForm.addEventListener("submit", function (event) {
            const budget = Number(document.getElementById("budget").value);

            if (!Number.isFinite(budget) || budget <= 0) {
                event.preventDefault();
                alert("Please enter a valid budget.");
            }
        });
    }

    // Delete confirmation
    document.querySelectorAll(".delete-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!confirm("Are you sure you want to delete this expense?")) {
                event.preventDefault();
            }
        });
    });

});