/**
 * Scholarship Email Automation - Frontend JavaScript
 * Handles all user interactions and API calls
 */

// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let selectedProfessors = [];
let uploadedFiles = {};
let generatedEmails = []; // Store list of {professor, email_content}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    loadStats();
    loadProfessors();
});

// Initialize application
function initializeApp() {
    console.log('Scholarship Email Automation initialized');
}

// Setup all event listeners
function setupEventListeners() {
    // CSV upload
    document.getElementById('csv-upload-input').addEventListener('change', uploadCSV);

    // Field filter
    document.getElementById('field-filter').addEventListener('change', filterProfessors);

    // Search
    document.getElementById('search-professor').addEventListener('input', searchProfessors);

    // File uploads
    setupFileUpload('cv-upload', 'cv-name');
    setupFileUpload('degree-upload', 'degree-name');
    setupFileUpload('transcript-upload', 'transcript-name');
    setupFileUpload('proposal-upload', 'proposal-name');

    // Select All
    document.getElementById('select-all-professors').addEventListener('click', toggleSelectAll);

    // Buttons
    document.getElementById('upload-btn').addEventListener('click', uploadDocuments);
    document.getElementById('validate-btn').addEventListener('click', validateCredentials);
    document.getElementById('generate-btn').addEventListener('click', generateEmailsAction);
    document.getElementById('send-btn').addEventListener('click', sendEmailsAction);

    // Regenerate button (will be set up after first generation)
    const regenerateBtn = document.getElementById('regenerate-btn');
    if (regenerateBtn) {
        regenerateBtn.addEventListener('click', generateEmail);
    }
}

// Load system stats
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        const data = await response.json();

        document.getElementById('professor-count').textContent = data.professors_in_database || '0';
        document.getElementById('csv-source').textContent = data.csv_source === 'uploaded' ? '📤 Custom' : '📋 Default';

        // Update model status with color coding
        const statusEl = document.getElementById('system-status');
        if (data.model_status === 'completed') {
            statusEl.textContent = '✅ Ready';
            statusEl.style.color = '#10b981';
        } else if (data.model_status === 'training') {
            statusEl.textContent = '⏳ Training';
            statusEl.style.color = '#f59e0b';
        } else if (data.model_status === 'not_started') {
            statusEl.textContent = '⚠️ Not Started';
            statusEl.style.color = '#ef4444';
        } else {
            statusEl.textContent = '❌ Error';
            statusEl.style.color = '#ef4444';
        }

        // Show tooltip with message
        statusEl.title = data.model_message || '';

    } catch (error) {
        console.error('Error loading stats:', error);
        document.getElementById('system-status').textContent = '✗ Offline';
    }
}

// Upload custom CSV
async function uploadCSV(event) {
    const file = event.target.files[0];
    if (!file) return;

    const statusDiv = document.getElementById('csv-upload-status');
    statusDiv.style.display = 'block';
    statusDiv.className = 'csv-upload-status';
    statusDiv.textContent = 'Uploading...';

    try {
        const formData = new FormData();
        formData.append('csv_file', file);

        const response = await fetch(`${API_BASE_URL}/upload-csv`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            statusDiv.className = 'csv-upload-status success';
            statusDiv.textContent = `✓ ${data.message}`;
            showToast(`Uploaded ${data.professors_count} professors`, 'success');

            // Reload stats and professors
            loadStats();
            loadProfessors();
        } else {
            if (data.errors) {
                const errorMsgs = data.errors.map(e => `Row ${e.row}: ${e.errors.join(', ')}`).join('\n');
                statusDiv.className = 'csv-upload-status error';
                statusDiv.innerText = `✗ CSV Validation Errors:\n${errorMsgs}`;
                showToast(`CSV validation failed with ${data.total_errors} errors`, 'error');
            } else {
                throw new Error(data.detail || 'Upload failed');
            }
        }
    } catch (error) {
        console.error('CSV upload error:', error);
        statusDiv.className = 'csv-upload-status error';
        statusDiv.textContent = `✗ ${error.message}`;
        showToast('CSV upload failed', 'error');
    }
}

// Load professors from API
async function loadProfessors(field = null) {
    const tbody = document.getElementById('professor-tbody');
    tbody.innerHTML = '<tr><td colspan="5" class="loading-row">Loading professors...</td></tr>';

    try {
        const url = field ? `${API_BASE_URL}/professors?field=${encodeURIComponent(field)}` : `${API_BASE_URL}/professors`;
        const response = await fetch(url);
        const data = await response.json();

        displayProfessors(data.professors);
    } catch (error) {
        console.error('Error loading professors:', error);
        tbody.innerHTML = '<tr><td colspan="5" class="loading-row">Error loading professors</td></tr>';
        showToast('Failed to load professors', 'error');
    }
}

// Display professors in table
function displayProfessors(professors) {
    const tbody = document.getElementById('professor-tbody');

    if (!professors || professors.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="loading-row">No professors found</td></tr>';
        return;
    }

    tbody.innerHTML = professors.map((prof, index) => `
        <tr onclick="toggleProfessor(${index})" data-index="${index}">
            <td><input type="checkbox" class="prof-checkbox" value="${index}" onchange="toggleProfessor(${index}); event.stopPropagation()"></td>
            <td>${prof.name || 'N/A'}</td>
            <td>${prof.university || 'N/A'}</td>
            <td>${prof.department || 'N/A'}</td>
            <td>${prof.field || 'N/A'}</td>
        </tr>
    `).join('');

    // Store professors in global scope
    window.professors = professors;
}

// Toggle professor selection
function toggleProfessor(index) {
    const professors = window.professors;
    if (!professors || !professors[index]) return;

    const prof = professors[index];
    const existingIndex = selectedProfessors.findIndex(p => p.email === prof.email);

    if (existingIndex > -1) {
        selectedProfessors.splice(existingIndex, 1);
    } else {
        selectedProfessors.push(prof);
    }

    updateSelectionUI();
}

// Toggle Select All
function toggleSelectAll(e) {
    const isChecked = e.target.checked;
    const professors = window.professors;

    if (isChecked) {
        selectedProfessors = [...professors];
    } else {
        selectedProfessors = [];
    }

    updateSelectionUI();
}

function updateSelectionUI() {
    const professors = window.professors;
    const tbody = document.getElementById('professor-tbody');
    const rows = tbody.querySelectorAll('tr');

    rows.forEach((row, idx) => {
        const prof = professors[idx];
        const isSelected = selectedProfessors.some(p => p.email === prof.email);
        const checkbox = row.querySelector('.prof-checkbox');

        if (isSelected) {
            row.classList.add('selected');
            if (checkbox) checkbox.checked = true;
        } else {
            row.classList.remove('selected');
            if (checkbox) checkbox.checked = false;
        }
    });

    const selectAll = document.getElementById('select-all-professors');
    selectAll.checked = professors && professors.length > 0 && selectedProfessors.length === professors.length;

    // Update summary
    const selectedDiv = document.getElementById('selected-professor');
    const infoDiv = document.getElementById('professor-info');
    const countEl = document.getElementById('selected-count');

    countEl.textContent = selectedProfessors.length;

    if (selectedProfessors.length > 0) {
        selectedDiv.style.display = 'block';
        if (selectedProfessors.length === 1) {
            const p = selectedProfessors[0];
            infoDiv.innerHTML = `
                <div><strong>Name</strong><span>${p.name}</span></div>
                <div><strong>University</strong><span>${p.university}</span></div>
                <div><strong>Email</strong><span>${p.email}</span></div>
            `;
        } else {
            infoDiv.innerHTML = `<div><strong>Bulk Action</strong><span>${selectedProfessors.length} professors selected</span></div>`;
        }
    } else {
        selectedDiv.style.display = 'none';
    }
}

// Filter professors by field
function filterProfessors() {
    const field = document.getElementById('field-filter').value;
    loadProfessors(field || null);
}

// Search professors
function searchProfessors() {
    const searchTerm = document.getElementById('search-professor').value.toLowerCase();
    const rows = document.querySelectorAll('#professor-tbody tr');

    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(searchTerm) ? '' : 'none';
    });
}

// Setup file upload display
function setupFileUpload(inputId, displayId) {
    const input = document.getElementById(inputId);
    const display = document.getElementById(displayId);

    input.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            display.textContent = `✓ ${file.name}`;
            uploadedFiles[inputId] = file;
        } else {
            display.textContent = '';
            delete uploadedFiles[inputId];
        }
    });
}

// Upload documents
async function uploadDocuments() {
    const userName = document.getElementById('user-name').value;

    if (!userName) {
        showToast('Please enter your name first', 'error');
        return;
    }

    const cvFile = document.getElementById('cv-upload').files[0];
    if (!cvFile) {
        showToast('CV is required', 'error');
        return;
    }

    const btn = document.getElementById('upload-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');

    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-block';

    try {
        const formData = new FormData();
        formData.append('user_name', userName);
        formData.append('cv', cvFile);

        const degreeFile = document.getElementById('degree-upload').files[0];
        if (degreeFile) formData.append('degree', degreeFile);

        const transcriptFile = document.getElementById('transcript-upload').files[0];
        if (transcriptFile) formData.append('transcript', transcriptFile);

        const proposalFile = document.getElementById('proposal-upload').files[0];
        if (proposalFile) formData.append('proposal', proposalFile);

        const response = await fetch(`${API_BASE_URL}/upload-documents`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            const statusDiv = document.getElementById('upload-status');
            statusDiv.className = 'upload-status success';
            statusDiv.textContent = `✓ Uploaded ${data.files.length} file(s) successfully`;
            statusDiv.style.display = 'block';
            showToast('Documents uploaded successfully', 'success');
        } else {
            throw new Error(data.detail || 'Upload failed');
        }
    } catch (error) {
        console.error('Upload error:', error);
        const statusDiv = document.getElementById('upload-status');
        statusDiv.className = 'upload-status error';
        statusDiv.textContent = `✗ ${error.message}`;
        statusDiv.style.display = 'block';
        showToast('Upload failed', 'error');
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Validate email credentials
async function validateCredentials() {
    const email = document.getElementById('sender-email').value;
    const password = document.getElementById('sender-password').value;

    if (!email || !password) {
        showToast('Please enter email and password', 'error');
        return;
    }

    const btn = document.getElementById('validate-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');

    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-block';

    try {
        const response = await fetch(`${API_BASE_URL}/validate-credentials`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();
        const statusDiv = document.getElementById('validation-status');

        if (data.valid) {
            statusDiv.className = 'validation-status success';
            statusDiv.textContent = '✓ Credentials are valid';
            showToast('Credentials validated', 'success');
        } else {
            statusDiv.className = 'validation-status error';
            statusDiv.textContent = `✗ ${data.message}`;
            showToast('Invalid credentials', 'error');
        }

        statusDiv.style.display = 'block';
    } catch (error) {
        console.error('Validation error:', error);
        showToast('Validation failed', 'error');
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Generate emails with AI
async function generateEmailsAction() {
    // Validate form
    const userProfile = {
        name: document.getElementById('user-name').value,
        email: document.getElementById('user-email').value,
        cgpa: document.getElementById('user-cgpa').value,
        field: document.getElementById('user-field').value,
        graduation_year: document.getElementById('user-graduation').value,
        university: document.getElementById('user-university').value,
        projects: document.getElementById('user-projects').value
    };

    if (!userProfile.name || !userProfile.email || !userProfile.cgpa || !userProfile.field) {
        showToast('Please fill in all required user information', 'error');
        return;
    }

    if (selectedProfessors.length === 0) {
        showToast('Please select at least one professor', 'error');
        return;
    }

    const btn = document.getElementById('generate-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');

    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-block';

    try {
        generatedEmails = [];
        // For simplicity, we'll generate for the first one to preview, 
        // but in batch mode, we technically generate all in background or on send
        const previewProf = selectedProfessors[0];

        const response = await fetch(`${API_BASE_URL}/generate-email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_profile: userProfile,
                professor_name: previewProf.name,
                professor_email: previewProf.email,
                professor_university: previewProf.university,
                professor_department: previewProf.department || 'Computer Science',
                professor_field: previewProf.field
            })
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById('email-subject').value = data.subject;
            document.getElementById('email-body').value = data.body;
            document.getElementById('email-preview').style.display = 'block';

            const countMsg = selectedProfessors.length > 1 ? ` (Preview for ${previewProf.name})` : '';
            document.querySelector('#email-preview h3').textContent = `Email Preview${countMsg}`;

            showToast(`Preview generated for ${previewProf.name}`, 'success');
        } else {
            throw new Error(data.detail || 'Generation failed');
        }
    } catch (error) {
        console.error('Generation error:', error);
        showToast(`Generation failed: ${error.message}`, 'error');
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Send emails (Single or Batch)
async function sendEmailsAction() {
    const senderEmail = document.getElementById('sender-email').value;
    const senderPassword = document.getElementById('sender-password').value;
    const userName = document.getElementById('user-name').value;
    const subjectTemplate = document.getElementById('email-subject').value;
    const bodyTemplate = document.getElementById('email-body').value;
    const scheduleTime = document.getElementById('schedule-time').value;

    if (!senderEmail || !senderPassword) {
        showToast('Please enter email credentials', 'error');
        return;
    }

    if (selectedProfessors.length === 0) {
        showToast('No professors selected', 'error');
        return;
    }

    const btn = document.getElementById('send-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');

    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline-block';

    try {
        let scount = 0;
        let fcount = 0;

        // For simplicity in this demo, we loop through and send individual requests
        // A production system would use a batch endpoint as defined in main.py
        for (const prof of selectedProfessors) {
            const response = await fetch(`${API_BASE_URL}/send-email`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    sender_email: senderEmail,
                    sender_password: senderPassword,
                    recipient_email: prof.email,
                    subject: subjectTemplate.replace('{name}', prof.name).replace('{university}', prof.university),
                    body: bodyTemplate.replace('{name}', prof.name).replace('{university}', prof.university),
                    user_name: userName,
                    scheduled_time: scheduleTime || null
                })
            });

            const data = await response.json();
            if (data.success) scount++; else fcount++;
        }

        const statusDiv = document.getElementById('send-status');
        statusDiv.style.display = 'block';

        if (fcount === 0) {
            statusDiv.className = 'send-status success';
            statusDiv.textContent = `✓ Successfully ${scheduleTime ? 'scheduled' : 'sent'} ${scount} email(s)`;
            showToast(`${scount} emails processed`, 'success');
        } else {
            statusDiv.className = 'send-status error';
            statusDiv.textContent = `⚠ Processed: ${scount} success, ${fcount} failed`;
            showToast('Some emails failed to send', 'error');
        }

    } catch (error) {
        console.error('Send error:', error);
        const statusDiv = document.getElementById('send-status');
        statusDiv.className = 'send-status error';
        statusDiv.textContent = `✗ ${error.message}`;
        statusDiv.style.display = 'block';
        showToast('Batch send failed', 'error');
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Show toast notification
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
