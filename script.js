// API Base URL
const API_BASE = 'http://localhost:5000/api';

// Helper Functions
function getCurrentDate() {
    return new Date().toLocaleDateString('en-CA');
}

function formatDate(date) {
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(date).toLocaleDateString('en-US', options);
}

function formatTime(timeString) {
    // Handle both full datetime and time-only strings
    if (!timeString) return 'N/A';
    
    try {
        // If it's just a time string like "09:00:00"
        if (timeString.match(/^\d{2}:\d{2}:\d{2}$/)) {
            const [hours, minutes] = timeString.split(':');
            const hour = parseInt(hours);
            const ampm = hour >= 12 ? 'PM' : 'AM';
            const hour12 = hour % 12 || 12;
            return `${hour12}:${minutes} ${ampm}`;
        }
        // Otherwise treat as full datetime
        return new Date(timeString).toLocaleTimeString('en-US', { 
            hour: '2-digit', 
            minute: '2-digit',
            hour12: true 
        });
    } catch (e) {
        return timeString;
    }
}

// Show notification
function showNotification(message, type = 'success') {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10B981' : '#EF4444'};
        color: white;
        padding: 1rem 2rem;
        border-radius: 10px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Navigation
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', function(e) {
        e.preventDefault();
        const page = this.dataset.page;
        
        // Update active nav item
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        this.classList.add('active');
        
        // Show corresponding page
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById(`${page}-page`).classList.add('active');
        
        // Refresh data for the page
        if (page === 'dashboard') loadDashboard();
        if (page === 'students') loadStudents();
        if (page === 'analytics') loadAnalytics();
    });
});

// Dashboard Functions
async function loadDashboard() {
    try {
        // Get stats
        const statsResponse = await fetch(`${API_BASE}/stats`);
        const stats = await statsResponse.json();
        
        // Update current date
        document.getElementById('current-date').textContent = formatDate(stats.date);
        
        // Update stats
        document.getElementById('present-count').textContent = stats.present_count;
        document.getElementById('absent-count').textContent = stats.absent_count;
        document.getElementById('total-students').textContent = stats.total_students;
        document.getElementById('attendance-rate').textContent = stats.attendance_rate + '%';
        
        // Get attendance records
        const attendanceResponse = await fetch(`${API_BASE}/attendance?date=${getCurrentDate()}`);
        const attendance = await attendanceResponse.json();
        
        // Load attendance table
        const tbody = document.getElementById('attendance-table-body');
        tbody.innerHTML = '';
        
        if (attendance.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="empty-state">No attendance records yet</td></tr>';
        } else {
            attendance.forEach(record => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${record.Name}</td>
                    <td>${formatTime(record.Time)}</td>
                    <td><span class="badge badge-${record.Status === 'Late' ? 'warning' : 'success'}">${record.Status}</span></td>
                `;
                tbody.appendChild(row);
            });
        }
        
        // Load absent students
        await loadAbsentStudents();
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showNotification('Error loading dashboard data', 'error');
    }
}

async function loadAbsentStudents() {
    try {
        const statsResponse = await fetch(`${API_BASE}/stats`);
        const stats = await statsResponse.json();
        
        const studentsResponse = await fetch(`${API_BASE}/students`);
        const students = await studentsResponse.json();
        
        const attendanceResponse = await fetch(`${API_BASE}/attendance?date=${getCurrentDate()}`);
        const attendance = await attendanceResponse.json();
        
        const presentNames = attendance.map(r => r.Name.toUpperCase());
        const absentStudents = Object.keys(students).filter(key => !presentNames.includes(key));
        
        const absentList = document.getElementById('absent-students-list');
        absentList.innerHTML = '';
        
        if (absentStudents.length === 0) {
            absentList.innerHTML = '<p class="empty-state">All students are present! 🎉</p>';
        } else {
            absentStudents.forEach(key => {
                const student = students[key];
                const item = document.createElement('div');
                item.className = 'absent-item';
                item.textContent = student.name;
                absentList.appendChild(item);
            });
        }
    } catch (error) {
        console.error('Error loading absent students:', error);
    }
}

function refreshAttendance() {
    loadDashboard();
    showNotification('Dashboard refreshed!');
}

async function downloadAttendance() {
    try {
        const today = getCurrentDate();
        const response = await fetch(`${API_BASE}/attendance?date=${today}`);
        const data = await response.json();
        
        if (data.length === 0) {
            showNotification('No attendance data to download', 'error');
            return;
        }
        
        // Convert to CSV
        const headers = ['Name', 'Time', 'Status'];
        const csvContent = [
            headers.join(','),
            ...data.map(row => `${row.Name},${row.Time},${row.Status}`)
        ].join('\n');
        
        // Download
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Attendance_${today}.csv`;
        a.click();
        
        showNotification('Attendance downloaded!');
    } catch (error) {
        console.error('Error downloading attendance:', error);
        showNotification('Error downloading attendance', 'error');
    }
}

// Students Functions
async function loadStudents() {
    try {
        const response = await fetch(`${API_BASE}/students`);
        const students = await response.json();
        
        const grid = document.getElementById('students-grid');
        grid.innerHTML = '';
        
        if (Object.keys(students).length === 0) {
            grid.innerHTML = '<p class="empty-state">No students registered yet</p>';
            return;
        }
        
        Object.entries(students).forEach(([key, student]) => {
            const card = document.createElement('div');
            card.className = 'student-card';
            card.onclick = () => openEditStudentModal(key, student);
            
            card.innerHTML = `
                <img src="/api/student-image/${key}" class="student-image" onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22200%22><rect fill=%22%23374151%22 width=%22200%22 height=%22200%22/><text x=%2250%%22 y=%2250%%22 text-anchor=%22middle%22 dy=%22.3em%22 fill=%22%23fff%22 font-size=%2280%22>?</text></svg>'" alt="${student.name}">
                <h4 class="student-name">${student.name}</h4>
                <div class="student-info">
                    ${student.id ? `<span>ID: ${student.id}</span>` : ''}
                    ${student.class ? `<span>Class: ${student.class}${student.section ? '-' + student.section : ''}</span>` : ''}
                    ${student.email ? `<span>📧 ${student.email}</span>` : ''}
                    ${student.phone ? `<span>📱 ${student.phone}</span>` : ''}
                </div>
            `;
            
            grid.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading students:', error);
        showNotification('Error loading students', 'error');
    }
}

// Search students
document.getElementById('student-search')?.addEventListener('input', function(e) {
    const searchTerm = e.target.value.toLowerCase();
    document.querySelectorAll('.student-card').forEach(card => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(searchTerm) ? 'block' : 'none';
    });
});

// Add Student Modal
function openAddStudentModal() {
    document.getElementById('add-student-modal').classList.add('active');
    document.getElementById('add-student-form').reset();
    document.getElementById('image-preview').innerHTML = '';
}

function closeAddStudentModal() {
    document.getElementById('add-student-modal').classList.remove('active');
}

// Preview image when selected
document.getElementById('student-image')?.addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById('image-preview').innerHTML = `
                <img src="${e.target.result}" style="max-width: 200px; margin-top: 10px; border-radius: 10px;">
            `;
        };
        reader.readAsDataURL(file);
    }
});

async function addStudent(event) {
    event.preventDefault();
    
    const name = document.getElementById('student-name').value;
    const id = document.getElementById('student-id').value;
    const studentClass = document.getElementById('student-class').value;
    const section = document.getElementById('student-section').value;
    const email = document.getElementById('student-email').value;
    const phone = document.getElementById('student-phone').value;
    const imageFile = document.getElementById('student-image').files[0];
    
    if (!imageFile) {
        showNotification('Please select a student photo', 'error');
        return;
    }
    
    try {
        // Convert image to base64
        const reader = new FileReader();
        reader.onload = async function(e) {
            const imageData = e.target.result;
            
            const studentData = {
                name: name,
                id: id,
                class: studentClass,
                section: section,
                email: email,
                phone: phone,
                image: imageData
            };
            
            const response = await fetch(`${API_BASE}/students`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(studentData)
            });
            
            const result = await response.json();
            
            if (result.success) {
                showNotification(result.message);
                closeAddStudentModal();
                loadStudents();
            } else {
                showNotification('Error adding student', 'error');
            }
        };
        reader.readAsDataURL(imageFile);
    } catch (error) {
        console.error('Error adding student:', error);
        showNotification('Error adding student', 'error');
    }
}

// Edit Student Modal
function openEditStudentModal(key, student) {
    document.getElementById('edit-student-modal').classList.add('active');
    document.getElementById('edit-student-key').value = key;
    document.getElementById('edit-student-name').value = student.name;
    document.getElementById('edit-student-id').value = student.id || '';
    document.getElementById('edit-student-class').value = student.class || '';
    document.getElementById('edit-student-section').value = student.section || '';
    document.getElementById('edit-student-email').value = student.email || '';
    document.getElementById('edit-student-phone').value = student.phone || '';
    
    // Show current image
    document.getElementById('edit-image-preview').innerHTML = `
        <img src="/api/student-image/${key}" style="max-width: 200px; margin-top: 10px; border-radius: 10px;" 
             onerror="this.style.display='none'">
    `;
}

function closeEditStudentModal() {
    document.getElementById('edit-student-modal').classList.remove('active');
}

document.getElementById('edit-student-image')?.addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById('edit-image-preview').innerHTML = `
                <img src="${e.target.result}" style="max-width: 200px; margin-top: 10px; border-radius: 10px;">
            `;
        };
        reader.readAsDataURL(file);
    }
});

async function updateStudent(event) {
    event.preventDefault();
    
    const key = document.getElementById('edit-student-key').value;
    const name = document.getElementById('edit-student-name').value;
    const id = document.getElementById('edit-student-id').value;
    const studentClass = document.getElementById('edit-student-class').value;
    const section = document.getElementById('edit-student-section').value;
    const email = document.getElementById('edit-student-email').value;
    const phone = document.getElementById('edit-student-phone').value;
    
    const studentData = {
        name: name,
        id: id,
        class: studentClass,
        section: section,
        email: email,
        phone: phone
    };
    
    try {
        const response = await fetch(`${API_BASE}/students/${key}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(studentData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification(result.message);
            closeEditStudentModal();
            loadStudents();
        } else {
            showNotification('Error updating student', 'error');
        }
    } catch (error) {
        console.error('Error updating student:', error);
        showNotification('Error updating student', 'error');
    }
}

async function deleteStudent() {
    const key = document.getElementById('edit-student-key').value;
    
    if (!confirm('Are you sure you want to delete this student? This action cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/students/${key}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification(result.message);
            closeEditStudentModal();
            loadStudents();
        } else {
            showNotification('Error deleting student', 'error');
        }
    } catch (error) {
        console.error('Error deleting student:', error);
        showNotification('Error deleting student', 'error');
    }
}

// Analytics Functions
async function loadAnalytics() {
    try {
        const response = await fetch(`${API_BASE}/analytics`);
        const data = await response.json();
        
        // Update stats
        document.getElementById('total-days').textContent = data.total_days;
        
        const avgAttendance = data.analytics.length > 0 
            ? (data.analytics.reduce((sum, s) => sum + s.percentage, 0) / data.analytics.length).toFixed(1)
            : 0;
        document.getElementById('avg-attendance').textContent = avgAttendance + '%';
        
        // Load analytics table
        const tbody = document.getElementById('analytics-table-body');
        tbody.innerHTML = '';
        
        if (data.analytics.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No analytics data available</td></tr>';
        } else {
            data.analytics.forEach(student => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${student.name}</td>
                    <td>${student.days_present}</td>
                    <td>${student.total_days}</td>
                    <td>${student.percentage}%</td>
                    <td><span class="badge badge-${student.status === 'Good' ? 'success' : student.status === 'Warning' ? 'warning' : 'danger'}">${student.status}</span></td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('Error loading analytics:', error);
        showNotification('Error loading analytics', 'error');
    }
}

async function downloadAnalytics() {
    try {
        const response = await fetch(`${API_BASE}/analytics`);
        const data = await response.json();
        
        if (data.analytics.length === 0) {
            showNotification('No analytics data to download', 'error');
            return;
        }
        
        // Convert to CSV
        const headers = ['Student Name', 'Days Present', 'Total Days', 'Attendance %', 'Status'];
        const csvContent = [
            headers.join(','),
            ...data.analytics.map(row => `${row.name},${row.days_present},${row.total_days},${row.percentage},${row.status}`)
        ].join('\n');
        
        // Download
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Analytics_${getCurrentDate()}.csv`;
        a.click();
        
        showNotification('Analytics downloaded!');
    } catch (error) {
        console.error('Error downloading analytics:', error);
        showNotification('Error downloading analytics', 'error');
    }
}

// Settings Functions
async function clearAttendanceRecords() {
    if (!confirm('⚠️ Are you sure you want to clear ALL attendance records? This action cannot be undone!')) {
        return;
    }
    
    if (!confirm('This is your final warning! All attendance data will be permanently deleted. Continue?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/clear-attendance`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification(result.message);
            loadDashboard();
            loadAnalytics();
        } else {
            showNotification('Error clearing records', 'error');
        }
    } catch (error) {
        console.error('Error clearing attendance:', error);
        showNotification('Error clearing records', 'error');
    }
}

// Initialize dashboard on page load
document.addEventListener('DOMContentLoaded', function() {
    loadDashboard();
    
    // Add CSS for animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
    `;
    document.head.appendChild(style);
});
