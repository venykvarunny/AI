const API_BASE = '/api';

// State Management
let currentTaskId = null;
let pollingInterval = null;

// DOM Elements
const newTaskTab = document.getElementById('newTaskTab');
const resultTab = document.getElementById('resultTab');
const historyList = document.getElementById('historyList');
const runBtn = document.getElementById('runBtn');
const historyTabBtn = document.querySelector('[data-tab="history"]');
const newTaskTabBtn = document.querySelector('[data-tab="new-task"]');
const finalResultContent = document.getElementById('finalResultContent');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadHistory();
});

// Routing/Tab Switching
function showTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(tab => tab.classList.add('hidden'));
    document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
    
    document.getElementById(tabId).classList.remove('hidden');
    document.querySelector(`[data-tab="${tabId.replace('Tab', '').toLowerCase()}"]`)?.classList.add('active');
}

newTaskTabBtn.addEventListener('click', () => {
    currentTaskId = null;
    if (pollingInterval) clearInterval(pollingInterval);
    showTab('newTaskTab');
});

historyTabBtn.addEventListener('click', () => {
    loadHistory();
    showTab('historyTab'); // Note: history logic is embedded in sidebar, but we could have a view
});

document.getElementById('backToNew').addEventListener('click', () => {
    showTab('newTaskTab');
});

// Run Task
runBtn.addEventListener('click', async () => {
    const content = document.getElementById('taskContent').value;
    const context = document.getElementById('taskContext').value;

    if (!content.trim() && !context.trim()) {
        showToast('Please provide either input content or a GitHub URL', 'error');
        return;
    }

    runBtn.disabled = true;
    runBtn.textContent = 'Orchestrating...';

    try {
        const resp = await fetch(`${API_BASE}/run`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: content,
                context: context
            })
        });

        const data = await resp.json();
        currentTaskId = data.task_id;
        showToast('Workflow initialized', 'success');
        
        // Start Polling
        showTab('resultTab');
        pollTask(currentTaskId);
        loadHistory();

    } catch (err) {
        showToast('Failed to start task', 'error');
        console.error(err);
    } finally {
        runBtn.disabled = false;
        runBtn.textContent = 'Initialize Agents';
    }
});

async function pollTask(taskId) {
    if (pollingInterval) clearInterval(pollingInterval);

    pollingInterval = setInterval(async () => {
        try {
            const resp = await fetch(`${API_BASE}/tasks/${taskId}`);
            const data = await resp.json();

            updateResultUI(data);

            if (data.status !== 'running') {
                clearInterval(pollingInterval);
                showToast(`Workflow ${data.status}`, data.status === 'completed' ? 'success' : 'error');
            }
        } catch (err) {
            console.error('Polling error:', err);
        }
    }, 2000);
}

function updateResultUI(task) {
    // Update Result
    if (task.result) {
        finalResultContent.innerHTML = marked.parse(task.result);
    } else if (task.error) {
        finalResultContent.innerHTML = `<div class="error-box">${task.error}</div>`;
    } else {
        finalResultContent.innerHTML = '<div class="loading-shimmer">Processing...</div>';
    }
}

async function loadHistory() {
    try {
        const resp = await fetch(`${API_BASE}/tasks`);
        const tasks = await resp.json();

        historyList.innerHTML = tasks.map(t => `
            <div class="history-item" onclick="viewTaskHistory('${t.task_id}')">
                <span class="type">${t.task_type.replace('_', ' ')}</span>
                <div class="preview">${t.preview || 'No result yet'}</div>
                <div class="time" style="font-size: 0.7rem; color: var(--text-secondary)">
                    ${new Date(t.created_at).toLocaleDateString()}
                </div>
            </div>
        `).join('');
    } catch (err) {
        console.error('Failed to load history:', err);
    }
}

window.viewTaskHistory = async (taskId) => {
    currentTaskId = taskId;
    showTab('resultTab');
    const resp = await fetch(`${API_BASE}/tasks/${taskId}`);
    const data = await resp.json();
    updateResultUI(data);
    if (data.status === 'running') pollTask(taskId);
};

function showToast(msg, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.className = `toast ${type}`;
    toast.classList.remove('hidden');
    setTimeout(() => toast.classList.add('hidden'), 3000);
}
