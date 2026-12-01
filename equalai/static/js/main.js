document.addEventListener('DOMContentLoaded', () => {
  const status = document.getElementById('status');
  const stage = document.getElementById('review_stage');
  if (!status || !stage) return;
  const allowed = {
    'Submitted': ['Complaint Submitted'],
    'Under Review': ['Initial Review', 'Under Investigation'],
    'Resolved': ['Final Decision'],
    'Rejected': ['Final Decision']
  };
  const updateStages = () => {
    const choices = allowed[status.value] || [];
    for (const option of stage.options) option.hidden = !choices.includes(option.value);
    if (!choices.includes(stage.value)) stage.value = choices[0] || '';
  };
  status.addEventListener('change', updateStages);
  updateStages();
});
