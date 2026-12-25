// Search and area filter on the home page. Without JavaScript every project is simply shown.
const bar = document.getElementById('filter');
const search = document.getElementById('search');
const buttons = [...bar.querySelectorAll('button')];
const areas = [...document.querySelectorAll('.area')];
let chosen = '';

function apply() {
  const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
  let total = 0;
  for (const area of areas) {
    let shown = 0;
    for (const card of area.querySelectorAll('.card')) {
      const match = (!chosen || area.dataset.area === chosen) && words.every((w) => card.dataset.words.includes(w));
      card.hidden = !match;
      shown += match;
    }
    area.hidden = !shown;
    area.classList.toggle('filtered', words.length > 0);
    total += shown;
  }
  document.getElementById('nothing').hidden = total > 0;
  document.getElementById('found').textContent = `${total} ${total === 1 ? 'project' : 'projects'} shown`;
}

function choose(area) {
  chosen = area;
  for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.area === area));
  apply();
}

for (const b of buttons) b.addEventListener('click', () => choose(b.dataset.area));
search.addEventListener('input', apply);
bar.hidden = false;
