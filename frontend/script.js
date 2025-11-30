const tasks = [];
const el = id => document.getElementById(id);
const resultsEl = el('results');
const statusEl = el('status');

function renderTasks(serverResponse) {
  resultsEl.innerHTML = '';
  if(!serverResponse || !serverResponse.length){
    resultsEl.innerHTML = '<p class="muted">No results. Add tasks and click Analyze.</p>';
    return;
  }
  serverResponse.forEach(t => {
    const taskDiv = document.createElement('div');
    taskDiv.className = 'task priority-' + (t.priority_label || 'medium').toLowerCase();
    taskDiv.innerHTML = `
      <div>
        <strong>${t.title} (${t.priority_label || 'Medium'})</strong> <span class="muted">(${t.due_date})</span>
        <div>${t.explanation || ''}</div>
      </div>
      <div style="text-align:right">
        <div>Score: <strong>${(t.score ?? t.priority_score ?? 0).toFixed ? (t.score ?? t.priority_score).toFixed(2) : (t.score ?? t.priority_score)}</strong></div>
        <div class="muted">Effort:${t.estimated_hours} Importance:${t.importance}</div>
      </div>
    `;
    resultsEl.appendChild(taskDiv);
  });
}

// helpers
function parseDependencies(value){
  return value.split(',').map(s=>s.trim()).filter(Boolean);
}

function addFormTask(e){
  e.preventDefault();
  const title = el('title').value.trim();
  const due_date = el('due_date').value;
  const estimated_hours = parseFloat(el('estimated_hours').value);
  const importance = parseInt(el('importance').value,10);
  const dependencies = el('dependencies').value ? parseDependencies(el('dependencies').value) : [];
  if(!title || !due_date || isNaN(estimated_hours) || isNaN(importance)){
    alert('Please fill all required fields correctly.');
    return;
  }
  const id = tasks.length + 1; // simple local id
  tasks.push({ id, title, due_date, estimated_hours, importance, dependencies });
  el('task-form').reset();
  renderTasks([]);
  statusEl.textContent = `${tasks.length} tasks ready`;
}

function loadJson(){
  try{
    const arr = JSON.parse(el('bulk-json').value);
    if(!Array.isArray(arr)) throw new Error('JSON must be an array');
    arr.forEach((t,i) => {
      // minimal validation & normalize
      const cleaned = {
        id: tasks.length + 1,
        title: t.title || `Task ${tasks.length + 1}`,
        due_date: t.due_date || new Date().toISOString().slice(0,10),
        estimated_hours: Number(t.estimated_hours || 1),
        importance: Math.min(10, Math.max(1, Number(t.importance || 5))),
        dependencies: Array.isArray(t.dependencies) ? t.dependencies : []
      };
      tasks.push(cleaned);
    });
    el('bulk-json').value = '';
    statusEl.textContent = `${tasks.length} tasks loaded`;
  }catch(err){
    alert('Invalid JSON: ' + err.message);
  }
}

async function analyzeTasks(){
  if(tasks.length === 0){ alert('Add some tasks first'); return; }
  const strategy = el('strategy').value;
  statusEl.textContent = 'Analyzing...';
  try{
    
    const resp = await fetch('http://localhost:8000/api/tasks/analyze/?strategy=' + encodeURIComponent(strategy), {
      method:'POST',
      headers:{ 'Content-Type':'application/json' },
      body: JSON.stringify({ tasks })
    });
    if(!resp.ok){
      const txt = await resp.text();
      throw new Error(`Server: ${resp.status} ${txt}`);
    }
    const data = await resp.json();
    
    renderTasks(data);
    statusEl.textContent = 'Done';
  }catch(err){
    statusEl.textContent = 'Error';
    resultsEl.innerHTML = `<div class="muted">Error: ${err.message}</div>`;
    console.error(err);
  }
}

async function getSuggest(){
  statusEl.textContent = 'Fetching suggestions...';
  try{
    const resp = await fetch('http://localhost:8000/api/tasks/suggest/');
    if(!resp.ok) throw new Error('Server returned ' + resp.status);
    const data = await resp.json();
    renderTasks(data);
    statusEl.textContent = 'Suggestions loaded';
  }catch(err){
    statusEl.textContent = 'Error';
    resultsEl.innerHTML = `<div class="muted">Error: ${err.message}</div>`;
  }
}

document.getElementById('task-form').addEventListener('submit', addFormTask);
document.getElementById('load-json').addEventListener('click', loadJson);
document.getElementById('analyze').addEventListener('click', analyzeTasks);
document.getElementById('clear-tasks').addEventListener('click', ()=>{ tasks.length = 0; statusEl.textContent='Cleared'; renderTasks([]) });
document.getElementById('suggest').addEventListener('click', getSuggest);

// initial render
renderTasks([]);