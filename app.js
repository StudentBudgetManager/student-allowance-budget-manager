const STORAGE_KEY = "student-allowance-budget-manager-web-v1";
const CURRENCY = new Intl.NumberFormat("en-PH", { style: "currency", currency: "PHP" });
const categories = {
  expense: ["Food", "Transportation", "School", "Personal", "Savings", "Other"],
  income: ["Allowance", "Gift", "Part-time work", "Other"]
};

const form = document.querySelector("#transaction-form");
const typeInput = document.querySelector("#transaction-type");
const descriptionInput = document.querySelector("#description-input");
const categoryInput = document.querySelector("#category-input");
const amountInput = document.querySelector("#amount-input");
const dateInput = document.querySelector("#date-input");
const limitInput = document.querySelector("#limit-input");
const transactionList = document.querySelector("#transaction-list");
const searchInput = document.querySelector("#search-input");
const filterInput = document.querySelector("#filter-input");
const installButton = document.querySelector("#install-button");

let installPrompt = null;
let state = loadState();

function localToday() {
  const now = new Date();
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

function loadState() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    return {
      limit: Number.isFinite(Number(saved.limit)) && saved.limit !== undefined ? Math.max(0, Number(saved.limit)) : 3000,
      transactions: Array.isArray(saved.transactions) ? saved.transactions : []
    };
  } catch {
    return { limit: 3000, transactions: [] };
  }
}

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function money(amount) {
  return CURRENCY.format(amount);
}

function updateCategories() {
  const options = categories[typeInput.value];
  categoryInput.replaceChildren();
  options.forEach((category) => {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    categoryInput.append(option);
  });
}

function updateSummary() {
  const income = state.transactions.filter((item) => item.type === "income").reduce((sum, item) => sum + item.amount, 0);
  const expenses = state.transactions.filter((item) => item.type === "expense").reduce((sum, item) => sum + item.amount, 0);
  const balance = income - expenses;
  const limit = Math.max(0, Number(state.limit) || 0);
  const percent = limit > 0 ? (expenses / limit) * 100 : expenses > 0 ? 100 : 0;

  document.querySelector("#balance-total").textContent = money(balance);
  document.querySelector("#balance-total").classList.toggle("negative", balance < 0);
  document.querySelector("#income-total").textContent = money(income);
  document.querySelector("#expense-total").textContent = money(expenses);
  limitInput.value = String(limit);
  document.querySelector("#limit-progress-bar").style.width = `${Math.min(percent, 100)}%`;
  document.querySelector("#limit-spent").textContent = `${money(expenses)} spent`;
  document.querySelector("#limit-percent").textContent = `${Math.round(percent)}% of limit`;
  const message = document.querySelector("#limit-message");
  message.classList.toggle("over", expenses > limit && limit > 0);
  if (limit === 0) message.textContent = "Set a limit above zero to track your spending plan.";
  else if (expenses > limit) message.textContent = `You are ${money(expenses - limit)} over your spending limit.`;
  else message.textContent = `${money(limit - expenses)} left in your spending limit.`;
}

function renderTransactions() {
  const term = searchInput.value.trim().toLocaleLowerCase();
  const filter = filterInput.value;
  const transactions = [...state.transactions]
    .filter((item) => (filter === "all" || item.type === filter))
    .filter((item) => `${item.description} ${item.category} ${item.date}`.toLocaleLowerCase().includes(term))
    .sort((a, b) => b.date.localeCompare(a.date) || b.id.localeCompare(a.id));

  document.querySelector("#record-count").textContent = `${transactions.length} ${transactions.length === 1 ? "record" : "records"}`;
  transactionList.replaceChildren();
  if (transactions.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    const content = document.createElement("div");
    const icon = document.createElement("span");
    icon.textContent = term || filter !== "all" ? "⌕" : "＋";
    const text = document.createElement("span");
    text.textContent = term || filter !== "all" ? "No matching transactions." : "No transactions yet. Add money received or spent to begin.";
    content.append(icon, text);
    empty.append(content);
    transactionList.append(empty);
    return;
  }

  transactions.forEach((item) => {
    const row = document.createElement("article");
    row.className = "transaction-row";
    const icon = document.createElement("span");
    icon.className = `transaction-icon ${item.type}`;
    icon.textContent = item.type === "income" ? "↓" : "↑";
    const details = document.createElement("div");
    const description = document.createElement("div");
    description.className = "transaction-description";
    description.textContent = item.description;
    const meta = document.createElement("div");
    meta.className = "transaction-meta";
    meta.textContent = `${item.category} · ${item.date}`;
    details.append(description, meta);
    const amount = document.createElement("strong");
    amount.className = `transaction-amount ${item.type}`;
    amount.textContent = `${item.type === "income" ? "+" : "−"}${money(item.amount)}`;
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "delete-button";
    remove.textContent = "×";
    remove.setAttribute("aria-label", `Delete ${item.description}`);
    remove.addEventListener("click", () => deleteTransaction(item.id));
    row.append(icon, details, amount, remove);
    transactionList.append(row);
  });
}

function render() {
  updateSummary();
  renderTransactions();
}

function deleteTransaction(id) {
  state.transactions = state.transactions.filter((item) => item.id !== id);
  saveState();
  render();
}

typeInput.addEventListener("change", updateCategories);
limitInput.addEventListener("input", () => {
  state.limit = Math.max(0, Number(limitInput.value) || 0);
  saveState();
  updateSummary();
});
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const description = descriptionInput.value.trim();
  const amount = Number(amountInput.value);
  if (!description || !Number.isFinite(amount) || amount <= 0 || !dateInput.value) {
    alert("Enter a description, a valid date, and an amount greater than zero.");
    return;
  }
  state.transactions.push({
    id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    type: typeInput.value,
    description,
    category: categoryInput.value,
    amount,
    date: dateInput.value
  });
  saveState();
  form.reset();
  dateInput.value = localToday();
  typeInput.value = "expense";
  updateCategories();
  descriptionInput.focus();
  render();
});
searchInput.addEventListener("input", renderTransactions);
filterInput.addEventListener("change", renderTransactions);

window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  installPrompt = event;
});
installButton.addEventListener("click", async () => {
  if (!installPrompt) {
    alert("To install, use your browser menu and choose Install app or Add to Home Screen.");
    return;
  }
  await installPrompt.prompt();
  installPrompt = null;
});
window.addEventListener("appinstalled", () => {
  installButton.textContent = "App installed";
  installButton.disabled = true;
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./service-worker.js").catch((error) => console.error("Offline support could not start:", error));
  });
}

dateInput.value = localToday();
updateCategories();
render();
