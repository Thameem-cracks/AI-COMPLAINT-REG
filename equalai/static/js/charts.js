document.addEventListener('DOMContentLoaded', () => {
  if (typeof Chart === 'undefined' || !window.equalAICharts) return;
  const data = window.equalAICharts;
  const purple = '#6d5ce7';
  const palette = ['#6d5ce7','#2f7dc8','#25a56c','#f2a23a','#e16573','#8d73c9','#47a4aa','#cf7b45','#5d83a2','#9cae54'];
  const labels = rows => rows.map(row => row.label);
  const values = rows => rows.map(row => row.count);
  const common = {responsive:true, maintainAspectRatio:false, plugins:{legend:{position:'bottom'}}};
  new Chart(document.getElementById('categoryChart'), {type:'pie',data:{labels:labels(data.categories),datasets:[{data:values(data.categories),backgroundColor:palette}]},options:common});
  new Chart(document.getElementById('statusChart'), {type:'bar',data:{labels:labels(data.statuses),datasets:[{label:'Complaints',data:values(data.statuses),backgroundColor:purple,borderRadius:7}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,ticks:{precision:0}}}}});
  new Chart(document.getElementById('monthlyChart'), {type:'line',data:{labels:labels(data.months),datasets:[{label:'Submissions',data:values(data.months),borderColor:purple,backgroundColor:'rgba(109,92,231,.12)',fill:true,tension:.3,pointRadius:4}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,ticks:{precision:0}}}}});
});
