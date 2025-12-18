// Basic frontend interactions for register/search/emergency
function escapeHtml(s) {
  return (s||'').toString().replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
}

// Register donor via AJAX
document.getElementById('donorAjaxBtn')?.addEventListener('click', async () => {
  const form = document.getElementById('donorForm');
  if (!form) return;
  const fd = new FormData(form);
  const payload = Object.fromEntries(fd.entries());
  if (!payload.name || !payload.blood || !payload.city) {
    document.getElementById('donorMsg').innerText = 'Please fill required fields';
    return;
  }
  try {
    const res = await fetch('/api/register_donor', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
    const j = await res.json();
    document.getElementById('donorMsg').innerText = j.message || 'Done';
    if (res.ok) form.reset();
  } catch (e) {
    console.error(e);
    document.getElementById('donorMsg').innerText = 'Error registering';
  }
});

// Search donors
document.getElementById('doSearch')?.addEventListener('click', async () => {
  const city = document.getElementById('searchCity')?.value || '';
  const blood = document.getElementById('searchBlood')?.value || '';
  const out = document.getElementById('results');
  if (!out) return;
  out.innerHTML = '<div class="muted">Searching...</div>';
  try {
    const res = await fetch(`/api/search_donors?city=${encodeURIComponent(city)}&blood=${encodeURIComponent(blood)}`);
    const list = await res.json();
    if (!list.length) { out.innerHTML = '<div class="muted">No donors found.</div>'; return; }
    out.innerHTML = '';
    list.forEach(d => {
      const el = document.createElement('div');
      el.className = 'donor-card';
      el.innerHTML = `<div class="font-semibold text-red-700">${escapeHtml(d.name)}</div>
                      <div class="muted">${escapeHtml(d.city)}</div>
                      <div style="margin-top:8px"><span style="background:#b71c1c;color:#fff;padding:6px 10px;border-radius:6px;font-weight:700">${escapeHtml(d.blood)}</span></div>
                      <div style="margin-top:8px">Phone: ${escapeHtml(d.phone||'-')}<br>Email: ${escapeHtml(d.email||'-')}</div>`;
      out.appendChild(el);
    });
  } catch (e) {
    out.innerHTML = '<div class="text-red-600">Search error</div>';
  }
});
