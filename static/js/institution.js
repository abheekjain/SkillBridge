let distChartInstance = null;
let gapsChartInstance = null;
let readinessChartInstance = null;

document.addEventListener('DOMContentLoaded', () => {
  loadInstitutionData();
});

async function loadInstitutionData() {
  try {
    const res = await fetch('/api/institution/analytics');
    const data = await res.json();
    renderInstitutionDashboard(data);
  } catch (err) {
    console.error(err);
  }
}

function renderInstitutionDashboard(data) {
  document.getElementById('instTotalStudents').innerText = data.total_students;
  document.getElementById('instPlacementReady').innerText = data.placement_ready;
  document.getElementById('instInternReady').innerText = data.internship_ready;
  document.getElementById('instAvgScore').innerText = `${data.avg_skill_score}%`;

  const charts = data.charts;

  const ctxDist = document.getElementById('skillDistChart').getContext('2d');
  if (distChartInstance) distChartInstance.destroy();
  distChartInstance = new Chart(ctxDist, {
    type: 'bar',
    data: {
      labels: charts.skill_distribution.labels,
      datasets: [{
        label: 'Average Score (%)',
        data: charts.skill_distribution.data,
        backgroundColor: '#4C4FC4',
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      scales: { y: { beginAtZero: true, max: 100 } }
    }
  });

  const ctxGaps = document.getElementById('skillGapsChart').getContext('2d');
  if (gapsChartInstance) gapsChartInstance.destroy();
  gapsChartInstance = new Chart(ctxGaps, {
    type: 'bar',
    data: {
      labels: charts.top_skill_gaps.labels,
      datasets: [{
        label: 'Proficiency Score (%)',
        data: charts.top_skill_gaps.data,
        backgroundColor: '#E15B4D',
        borderRadius: 6
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      scales: { x: { beginAtZero: true, max: 100 } }
    }
  });

  const ctxReadiness = document.getElementById('readinessChart').getContext('2d');
  if (readinessChartInstance) readinessChartInstance.destroy();
  readinessChartInstance = new Chart(ctxReadiness, {
    type: 'doughnut',
    data: {
      labels: charts.readiness_breakdown.labels,
      datasets: [{
        data: charts.readiness_breakdown.data,
        backgroundColor: ['#1E8E5A', '#F0A83C', '#E15B4D']
      }]
    },
    options: { responsive: true }
  });

  const rows = data.roster.map(s => `
    <tr>
      <td><div class="role-cell">${s.name}</div></td>
      <td>${s.department}</td>
      <td>${s.cgpa}</td>
      <td><span style="font-family:'Sora';font-weight:700;">${s.avg_score}%</span></td>
      <td><span class="status-pill ${s.readiness === 'Placement Ready' ? 'shortlisted' : (s.readiness === 'Internship Ready' ? 'review' : 'rejected')}">${s.readiness}</span></td>
    </tr>
  `).join('');

  document.getElementById('instTopStudentsTable').innerHTML = rows;
  document.getElementById('instFullRosterTable').innerHTML = rows;
}

function switchInstTab(tabId, el) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.getElementById(`tab-inst-${tabId}`).classList.add('active');

  if (el) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    el.classList.add('active');
  }
}
