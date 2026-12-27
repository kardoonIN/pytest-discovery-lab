const get = id => document.getElementById(id);
const modes = document.querySelectorAll("[data-mode]");
const login = "tests/test_auth.py::test_login";
const logout = "tests/test_auth.py::test_logout";
const examples = {
  swap: [[login, logout], [login, "tests/test_auth.py::test_reset"]],
  order: [[login, logout], [logout, login]],
  duplicate: [[login, login, logout], [login, logout]]
};

function read(id) {
  let names;
  try { names = JSON.parse(get(id).value); } catch { names = null; }
  if (!Array.isArray(names) || names.some(n => typeof n !== "string" || !n)) {
    throw new Error("Check " + id + ". Enter a JSON array of nonempty test IDs.");
  }
  return names;
}

function compare() {
  const counts = new Map();
  const result = document.querySelector(".result");
  try {
    for (const name of read("before")) counts.set(name, (counts.get(name) || 0) + 1);
    for (const name of read("after")) counts.set(name, (counts.get(name) || 0) - 1);
  } catch (error) {
    result.dataset.alert = true;
    get("summary").textContent = "Invalid snapshot · exit 2";
    get("diff").textContent = error.message;
    return;
  }
  const missing = [], added = [];
  for (const name of [...counts.keys()].sort()) {
    const delta = counts.get(name);
    for (let i = 0; i < Math.abs(delta); i++) {
      if (delta > 0) missing.push("- " + name);
      else added.push("+ " + name);
    }
  }
  result.dataset.alert = missing.length > 0;
  get("summary").textContent = missing.length + " missing, " + added.length + " added · exit " + Number(missing.length > 0);
  get("diff").textContent = missing.concat(added).join("\n") || "Same test IDs and frequencies.";
}

function select(mode) {
  for (const button of modes) button.setAttribute("aria-pressed", button.dataset.mode === mode);
  if (mode) {
    get("before").value = JSON.stringify(examples[mode][0], null, 2);
    get("after").value = JSON.stringify(examples[mode][1], null, 2);
  }
  compare();
}

for (const button of modes) button.onclick = () => select(button.dataset.mode);
for (const id of ["before", "after"]) get(id).oninput = () => select(null);
get("reset").onclick = () => select("swap");
for (const button of document.querySelectorAll("[data-copy]")) {
  button.onclick = async () => {
    const block = get(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(block.textContent);
      button.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(block);
      button.textContent = "Selected";
    }
    setTimeout(() => button.textContent = "Copy", 2000);
  };
}
select("swap");
