document.addEventListener('DOMContentLoaded', () => {
  loadIndustryData();
});

async function loadIndustryData() {
  try {
    const res = await fetch('/api/industry/dashboard-data');
    const data = await res.json();
    renderIndustryDashboard(data);
  } catch (err) {
    console.error(err);
  }
}

function renderIndustryDashboard(data) {
  const { stats, opportunities, applicants } = data;

  document.getElementById('statIndActiveOpps').innerText = stats.active_opportunities;
  document.getElementById('statIndApplicants').innerText = stats.total_applicants;
  document.getElementById('statIndShortlisted').innerText = stats.shortlisted_candidates;
  document.getElementById('statIndAvgMatch').innerText = stats.average_match;

  const rows = applicants.map(a => `
    <tr>
      <td>
        <div class="role-cell">${a.student_name}</div>
        <div class="co-cell">${a.department} · ${a.email}</div>
      </td>
      <td><strong>${a.role_applied}</strong></td>
      <td>
        <span style="font-family:'Sora';font-weight:700;color:var(--green);">${a.match_percentage}%</span>
      </td>
      <td>
        <span class="status-pill ${a.status.toLowerCase().replace(' ', '')}" id="pill-${a.application_id}">${a.status}</span>
      </td>
      <td>
        <div style="display:flex;gap:6px;">
          <button class="btn btn-primary btn-sm" onclick="updateAppStatus(${a.application_id}, 'Shortlisted')">Shortlist</button>
          <button class="btn btn-outline btn-sm" onclick="updateAppStatus(${a.application_id}, 'Rejected')">Reject</button>
        </div>
      </td>
    </tr>
  `).join('');

  document.getElementById('indApplicantsTable').innerHTML = rows;
  document.getElementById('indFullApplicantsTable').innerHTML = rows;

  document.getElementById('indOppsList').innerHTML = opportunities.map(o => `
    <div class="opp-card" style="grid-template-columns:1fr auto;">
      <div>
        <p class="opp-title">${o.title}</p>
        <p class="opp-sub">${o.location} · ${o.type} · ${o.stipend}</p>
        <span class="tag match">${o.applicants_count} Candidates Applied</span>
      </div>
      <span class="status-pill shortlisted">${o.status}</span>
    </div>
  `).join('');
}

async function updateAppStatus(appId, status) {
  try {
    const res = await fetch(`/api/industry/application/${appId}/status`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status })
    });
    const result = await res.json();
    if (result.success) {
      loadIndustryData();
    }
  } catch (err) {
    console.error(err);
  }
}

function openPostModal() {
  document.getElementById('postModal').classList.add('open');
}

function closePostModal() {
  document.getElementById('postModal').classList.remove('open');
}

async function submitPostOpportunity(e) {
  e.preventDefault();
  const formData = new FormData(e.target);
  const payload = Object.fromEntries(formData.entries());

  try {
    const res = await fetch('/api/industry/post-opportunity', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const result = await res.json();
    if (result.success) {
      closePostModal();
      e.target.reset();
      loadIndustryData();
      alert('New opportunity published to student feeds!');
    }
  } catch (err) {
    console.error(err);
  }
}

function switchIndustryTab(tabId, el) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.getElementById(`tab-ind-${tabId}`).classList.add('active');

  if (el) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    el.classList.add('active');
  }
}
