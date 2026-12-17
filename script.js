let DATA = { issues: [] };

async function load() {
  const res = await fetch('data.json');
  DATA = await res.json();
  buildFilters();
  renderRecent();
  render();
  document.getElementById('q').addEventListener('input', render);
  document.getElementById('authorFilter').addEventListener('change', render);
  document.getElementById('issueFilter').addEventListener('change', render);
  document.getElementById('clearBtn').addEventListener('click', () => {
    document.getElementById('q').value = '';
    document.getElementById('authorFilter').value = '';
    document.getElementById('issueFilter').value = '';
    render();
  });
}

function buildFilters() {
  const authors = new Set();
  const issues = new Set();
  [...DATA.issues].sort((a,b) => b.date.localeCompare(a.date)).forEach(iss => {
    issues.add(iss.id + ' — ' + iss.title);
    iss.articles.forEach(a => authors.add(a.author));
  });
  fill('authorFilter', [...authors].sort((a,b) => a.localeCompare(b)));
  fill('issueFilter', [...issues].sort().reverse());
}

function fill(id, values) {
  const el = document.getElementById(id);
  values.forEach(v => {
    const o = document.createElement('option');
    o.value = v; o.textContent = v;
    el.appendChild(o);
  });
}

function norm(s) { return (s || '').toLowerCase(); }

function renderRecent() {
  const box = document.getElementById('recentGrid');
  if (!box) return;
  const sorted = [...DATA.issues].sort((a, b) => b.date.localeCompare(a.date)).slice(0, 4);
  let html = '';
  sorted.forEach(iss => {
    const cover = iss.cover || 'assets/hero-banner.webp';
    html += `<a class="issue-card" href="${iss.pdf}" target="_blank" rel="noopener">
      <img src="${cover}" alt="Cover of Issue ${iss.id}, ${iss.title}">
      <div class="issue-card-body">
        <strong>Issue ${iss.id}</strong>
        <span>${iss.title}</span>
        <span class="card-meta">${iss.articles.length} articles • Read PDF →</span>
      </div>
    </a>`;
  });
  // Placeholder card so the grid invites the next issues, not a fake issue
  html += `<div class="issue-card add-card">
      <div class="add-cover">+ Add issue</div>
      <div class="issue-card-body">
        <strong>Next issue?</strong>
        <span>Send the PDF and its cover is made from page 1 automatically.</span>
        <span class="card-meta">Add it in data.json</span>
      </div>
    </div>`;
  box.innerHTML = html;
}

function render() {
  const q = norm(document.getElementById('q').value.trim());
  const author = document.getElementById('authorFilter').value;
  const issueSel = document.getElementById('issueFilter').value;
  const box = document.getElementById('results');
  let total = 0;
  let html = '';

  DATA.issues.forEach(iss => {
    if (issueSel && !(iss.id + ' — ' + iss.title === issueSel)) return;

    const matched = iss.articles.filter(a => {
      if (author && a.author !== author) return false;
      if (!q) return true;
      const hay = norm(a.title + ' ' + a.author + ' ' + a.keywords.join(' ') + ' ' + a.summary + ' ' + (a.text || '') + ' ' + iss.title + ' ' + iss.id);
      return q.split(/\s+/).every(w => hay.includes(w));
    });

    if (!matched.length) return;
    total += matched.length;
    html += `<article class="issue"><h2>Issue ${iss.id} — ${iss.title}</h2><p class="meta">${iss.month} ${iss.year} • ${iss.articles.length} articles</p>`;
    matched.forEach(a => {
      const idx = iss.articles.indexOf(a);
      const thumb = a.thumb ? `<img class="article-thumb" src="${a.thumb}" alt="">` : '';
      html += `<div class="article" data-issue="${iss.id}" data-idx="${idx}"><div class="article-main"><h3>${a.title}</h3><p class="by">by ${a.author}</p><p>${a.summary}</p><p class="tags">${a.keywords.map(k => '#' + k).join(' ')}</p><span class="read-btn">Read this article →</span></div>${thumb}</div>`;
    });
    html += `<a class="pdf-link" href="${iss.pdf}" target="_blank" rel="noopener">Read full issue (PDF) →</a></article>`;
  });

  box.innerHTML = html || '<p>No results. Try another keyword, author or issue.</p>';
  const countEl = document.getElementById('count');
  countEl.textContent = total ? '🔎 ' + total + ' article(s) found' : '🔎 No articles found';
  countEl.classList.remove('count-flash');
  void countEl.offsetWidth;
  countEl.classList.add('count-flash');
}

function escapeHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function showArticle(issueId, idx){
  const iss = DATA.issues.find(i => i.id === issueId);
  if(!iss) return;
  const a = iss.articles[idx];
  if(!a) return;
  const view = document.getElementById('articleView');
  view.hidden = false;
  const thumbHtml = a.thumb ? `<img class="article-thumb" src="${a.thumb}" alt="" style="float:right;margin:0 0 12px 12px">` : '';
  view.innerHTML = `${thumbHtml}<h2>${escapeHtml(a.title)}</h2><p class="by" style="font-weight:700">by ${escapeHtml(a.author)} • Issue ${iss.id} — ${iss.title}</p><p>${escapeHtml(a.text || a.summary)}</p><p class="tags">${a.keywords.map(k => '#' + k).join(' ')}</p><p><a class="pdf-link" href="${iss.pdf}" target="_blank" rel="noopener">Full issue PDF (for the original layout) →</a></p><button class="close-btn" type="button">Close article</button>`;
  window.scrollTo({top: 0, behavior:'smooth'});
  setTimeout(() => view.scrollIntoView({behavior:'smooth', block:'start'}), 50);
}
document.addEventListener('click', (e) => {
  const closeBtn = e.target.closest('.close-btn');
  if(closeBtn){
    const v = document.getElementById('articleView');
    v.hidden = true; v.innerHTML = '';
    const target = document.querySelector('.recent') || document.querySelector('.search-box');
    if(target) target.scrollIntoView({behavior:'smooth', block:'start'});
    return;
  }

  const el = e.target.closest('.article');
  if(el){ showArticle(el.dataset.issue, Number(el.dataset.idx)); }
});

load();
