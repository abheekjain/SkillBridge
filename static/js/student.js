let currentStudentData = null;
let selectedOpportunityId = null;

document.addEventListener('DOMContentLoaded', () => {
  loadStudentDashboard();
});

async function loadStudentDashboard() {
  try {
    const res = await fetch('/api/student/dashboard-data');
    if (!res.ok) throw new Error('Failed to fetch student data');
    const data = await res.json();
    currentStudentData = data;
    renderDashboard(data);
  } catch (err) {
    console.error(err);
  }
}

function renderDashboard(data) {
  const { student, opportunities, applications, learning } = data;

  document.getElementById('studentGreetingName').innerText = student.name.split(' ')[0];
  document.getElementById('userAvatar').innerText = student.initials;
  document.getElementById('sideCompletionPct').innerText = `${student.profile_completion}%`;
  document.getElementById('sideCompletionText').innerText = `${student.profile_completion}%`;
  document.getElementById('sideProgressBar').style.width = `${student.profile_completion}%`;

  document.getElementById('statOverallMatch').innerText = `${student.overall_match}%`;
  document.getElementById('statActiveApps').innerText = student.active_apps_count;
  document.getElementById('statShortlisted').innerText = student.shortlisted_count;
  document.getElementById('statSkillGaps').innerText = student.gaps.length;

  renderOpportunityList(opportunities.slice(0, 4), 'recommendedList');
  renderOpportunityList(opportunities, 'allOpportunitiesList');

  const chipsContainer = document.getElementById('dashSkillChips');
  chipsContainer.innerHTML = student.skills.map(s => `
    <span class="skill-chip ${s.score < 65 ? 'gap' : ''}">${s.name}</span>
  `).join('');

  const gapBarsContainer = document.getElementById('dashGapBars');
  gapBarsContainer.innerHTML = student.skills.slice(0, 3).map(s => `
    <div class="gap-bar">
      <span class="name">${s.name}</span>
      <div class="track"><div class="fill" style="width:${s.score}%;"></div></div>
      <span class="pct">${s.score}%</span>
    </div>
  `).join('');

  const fullProfileBars = document.getElementById('fullProfileBars');
  fullProfileBars.innerHTML = student.skills.map(s => `
    <div class="gap-bar" style="grid-template-columns:120px 1fr 40px;margin-bottom:12px;">
      <span class="name">${s.name}</span>
      <div class="track"><div class="fill" style="width:${s.score}%;"></div></div>
      <span class="pct">${s.score}%</span>
    </div>
  `).join('');

  const gapExplanationList = document.getElementById('gapExplanationList');
  gapExplanationList.innerHTML = student.gaps.map(g => `
    <div style="border:1px solid var(--line);border-radius:10px;padding:12px;">
      <div style="font-weight:700;color:var(--coral);font-size:13.5px;">⚠ ${g.name} (${g.score}%)</div>
      <p style="font-size:12.5px;color:var(--muted);margin:4px 0 8px;">Requirement threshold is 65%. Recommended to boost score for engineering internships.</p>
      <button class="btn btn-outline btn-sm" onclick="switchTab('learning')">View Learning Path</button>
    </div>
  `).join('');

  const appsTable = document.getElementById('dashAppsTable');
  appsTable.innerHTML = applications.map(a => `
    <tr>
      <td>
        <div class="role-cell">${a.role}</div>
        <div class="co-cell">${a.company}</div>
      </td>
      <td><span class="status-pill ${a.status.toLowerCase().replace(' ', '')}">${a.status}</span></td>
    </tr>
  `).join('');

  const allAppsTable = document.getElementById('allApplicationsTable');
  allAppsTable.innerHTML = applications.map(a => `
    <tr>
      <td>
        <div class="role-cell">${a.role}</div>
        <div class="co-cell">${a.company}</div>
      </td>
      <td>${a.applied_date}</td>
      <td><span class="status-pill ${a.status.toLowerCase().replace(' ', '')}">${a.status}</span></td>
    </tr>
  `).join('');

  const learningList = document.getElementById('learningList');
  learningList.innerHTML = learning.map(l => `
    <div class="opp-card" style="grid-template-columns:1fr auto;">
      <div>
        <p class="opp-title">${l.title}</p>
        <p class="opp-sub">${l.platform} · ${l.duration} · ${l.level}</p>
        <span class="tag match">Target Skill: ${l.skill}</span>
      </div>
      <button class="btn btn-primary btn-sm" onclick="alert('Accessing module: ' + '${l.title}')">Start Module</button>
    </div>
  `).join('');
}

function renderOpportunityList(opps, containerId) {
  const container = document.getElementById(containerId);
  container.innerHTML = opps.map(o => `
    <div class="opp-card" onclick="openOppModal(${o.id})">
      <div class="opp-logo" style="background:${getLogoBg(o.title)}">${o.company[0]}</div>
      <div>
        <p class="opp-title">${o.title}</p>
        <p class="opp-sub">${o.company} · ${o.location} · ${o.type}</p>
        <div class="tag-row">
          ${o.matched_skills.map(m => `<span class="tag match">${m.name} matched</span>`).join('')}
          ${o.missing_skills.map(g => `<span class="tag gap">${g.name} gap</span>`).join('')}
        </div>
      </div>
      <div class="match-ring">
        <div class="ring" style="--p:${o.match_percentage};"><span>${o.match_percentage}%</span></div>
        <span class="ring-label">Match</span>
      </div>
    </div>
  `).join('');
}

function getLogoBg(title) {
  if (title.includes('Data')) return 'linear-gradient(155deg,#4C4FC4,#3538A0)';
  if (title.includes('Frontend')) return 'linear-gradient(155deg,#E88A2A,#C96A10)';
  if (title.includes('Business')) return 'linear-gradient(155deg,#1E8E5A,#146B44)';
  return 'linear-gradient(155deg,#E15B4D,#B8392C)';
}

function switchTab(tabId, el) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.getElementById(`tab-${tabId}`).classList.add('active');

  if (el) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    el.classList.add('active');
  }
}

function openOppModal(oppId) {
  selectedOpportunityId = oppId;
  const opp = currentStudentData.opportunities.find(o => o.id === oppId);
  if (!opp) return;

  document.getElementById('modalOppTitle').innerText = opp.title;
  document.getElementById('modalOppSub').innerText = `${opp.company} · ${opp.location} · ${opp.duration}`;
  document.getElementById('modalMatchScore').innerText = `${opp.match_percentage}%`;
  document.getElementById('modalStipend').innerText = opp.stipend;
  document.getElementById('modalOppDesc').innerText = opp.description;

  document.getElementById('modalMatchedSkills').innerHTML = opp.matched_skills.length
    ? opp.matched_skills.map(m => `<span class="tag match">${m.name} (${m.student_level}%)</span>`).join('')
    : '<span style="font-size:12px;color:var(--muted)">None</span>';

  document.getElementById('modalMissingSkills').innerHTML = opp.missing_skills.length
    ? opp.missing_skills.map(g => `<span class="tag gap">${g.name} (Requires ${g.required_level}%)</span>`).join('')
    : '<span style="font-size:12px;color:var(--green)">No skill gaps! Perfect fit.</span>';

  const applyBtn = document.getElementById('modalApplyBtn');
  if (opp.is_applied) {
    applyBtn.innerText = 'Applied';
    applyBtn.disabled = true;
    applyBtn.classList.replace('btn-primary', 'btn-outline');
  } else {
    applyBtn.innerText = 'Apply Now';
    applyBtn.disabled = false;
    applyBtn.classList.replace('btn-outline', 'btn-primary');
  }

  document.getElementById('opportunityModal').classList.add('open');
}

function closeOppModal() {
  document.getElementById('opportunityModal').classList.remove('open');
}

async function submitApplication() {
  if (!selectedOpportunityId) return;
  const btn = document.getElementById('modalApplyBtn');
  btn.innerText = 'Applying...';

  try {
    const res = await fetch('/api/student/apply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ opportunity_id: selectedOpportunityId })
    });
    const result = await res.json();
    if (result.success) {
      btn.innerText = 'Applied';
      btn.disabled = true;
      btn.classList.replace('btn-primary', 'btn-outline');
      await loadStudentDashboard();
      setTimeout(closeOppModal, 600);
    } else {
      alert(result.message);
    }
  } catch (err) {
    console.error(err);
  }
}

async function openAssessmentModal() {
  try {
    const res = await fetch('/api/student/assessment-questions');
    const questions = await res.json();
    const container = document.getElementById('questionsContainer');
    
    container.innerHTML = questions.map(q => `
      <div style="border:1px solid var(--line);border-radius:10px;padding:14px;">
        <p style="margin:0 0 10px;font-size:13.5px;font-weight:600;">[${q.skill}] ${q.question}</p>
        <div style="display:flex;flex-direction:column;gap:6px;font-size:13px;">
          ${Object.entries(q.options).map(([optKey, optVal]) => `
            <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
              <input type="radio" name="question_${q.id}" value="${optKey}" required>
              <span><strong>${optKey}:</strong> ${optVal}</span>
            </label>
          `).join('')}
        </div>
      </div>
    `).join('');

    document.getElementById('assessmentModal').classList.add('open');
  } catch (err) {
    console.error(err);
  }
}

function closeAssessmentModal() {
  document.getElementById('assessmentModal').classList.remove('open');
}

async function submitAssessment(e) {
  e.preventDefault();
  const form = document.getElementById('assessmentForm');
  const formData = new FormData(form);
  const answers = {};

  formData.forEach((val, key) => {
    const qId = key.replace('question_', '');
    answers[qId] = val;
  });

  try {
    const res = await fetch('/api/student/submit-assessment', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers })
    });
    const result = await res.json();
    if (result.success) {
      closeAssessmentModal();
      await loadStudentDashboard();
      alert('Skill assessment evaluated! Your profile proficiencies and opportunity match percentages have been dynamically updated.');
    }
  } catch (err) {
    console.error(err);
  }
}

function filterOpportunities(query) {
  if (!currentStudentData) return;
  const q = query.toLowerCase();
  const filtered = currentStudentData.opportunities.filter(o =>
    o.title.toLowerCase().includes(q) ||
    o.company.toLowerCase().includes(q) ||
    o.matched_skills.some(m => m.name.toLowerCase().includes(q))
  );
  renderOpportunityList(filtered, 'allOpportunitiesList');
}
