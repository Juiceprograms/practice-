// Get backend URL
const BACKEND_URL = 'https://college-scout-hub-1.preview.emergentagent.com';
const API_URL = `${BACKEND_URL}/api`;

// Check authentication
const token = localStorage.getItem('token');
if (!token) {
    window.location.href = 'auth.html';
}

// Logout functionality
document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('token');
    window.location.href = 'index.html';
});

let allPrograms = [];
let filteredPrograms = [];

// Load all programs
async function loadPrograms() {
    try {
        const response = await fetch(`${API_URL}/programs/browse`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            allPrograms = await response.json();
            filteredPrograms = [...allPrograms];
            displayPrograms();
        } else {
            console.error('Failed to load programs');
        }
    } catch (error) {
        console.error('Error loading programs:', error);
    }
}

// Display programs
function displayPrograms() {
    const container = document.getElementById('programs-container');
    const noResults = document.getElementById('no-results');
    
    if (filteredPrograms.length === 0) {
        container.innerHTML = '';
        noResults.classList.remove('hidden');
        return;
    }
    
    noResults.classList.add('hidden');
    
    container.innerHTML = filteredPrograms.map(program => `
        <div class="bg-surface border border-white/10 rounded-sm p-6 hover:border-electric/30 transition-all">
            <div class="flex items-start justify-between mb-4">
                <div>
                    <h3 class="font-heading text-xl font-bold uppercase tracking-tight text-white mb-1">
                        ${program.college}
                    </h3>
                    <p class="text-gray-400 text-sm">${program.location}</p>
                </div>
                <div class="bg-electric/10 border border-electric/30 rounded-sm px-3 py-1">
                    <span class="text-electric font-bold text-sm">${program.program_level}</span>
                </div>
            </div>
            
            <div class="space-y-2 mb-4">
                ${program.conference ? `
                <div class="flex items-center gap-2 text-sm">
                    <i data-lucide="shield" class="w-4 h-4 text-gray-500"></i>
                    <span class="text-gray-400">${program.conference}</span>
                </div>
                ` : ''}
                <div class="flex items-center gap-2 text-sm">
                    <i data-lucide="graduation-cap" class="w-4 h-4 text-gray-500"></i>
                    <span class="text-gray-400">GPA: ${program.gpa_requirement}</span>
                </div>
                <div class="flex items-center gap-2 text-sm">
                    <i data-lucide="user" class="w-4 h-4 text-gray-500"></i>
                    <span class="text-gray-400">${program.title} - ${program.coach_name}</span>
                </div>
            </div>
            
            <div class="border-t border-white/10 pt-4 mb-4">
                <p class="text-gray-400 text-sm mb-2"><strong class="text-white">Coaching Style:</strong></p>
                <p class="text-gray-500 text-sm line-clamp-2">${program.style_of_coaching || 'Not specified'}</p>
            </div>
            
            <button onclick="viewProgram('${program.user_id}')" class="w-full bg-electric hover:bg-electric/90 text-white font-bold uppercase tracking-wider px-4 py-3 rounded-sm flex items-center justify-center gap-2 text-sm">
                <span>View Full Profile</span>
                <i data-lucide="arrow-right" class="w-4 h-4"></i>
            </button>
        </div>
    `).join('');
    
    // Reinitialize Lucide icons
    lucide.createIcons();
}

// Filter programs
function applyFilters() {
    const divisionFilter = document.getElementById('division-filter').value;
    const locationFilter = document.getElementById('location-filter').value;
    const gpaFilter = parseFloat(document.getElementById('gpa-filter').value) || 0;
    
    filteredPrograms = allPrograms.filter(program => {
        // Division filter
        if (divisionFilter && program.program_level !== divisionFilter) {
            return false;
        }
        
        // Location filter
        if (locationFilter) {
            if (!program.location.includes(locationFilter)) {
                return false;
            }
        }
        
        // GPA filter
        if (gpaFilter > 0) {
            // Extract min GPA from requirement string (e.g., "2.5–3.0" or "2.0+")
            const gpaMatch = program.gpa_requirement.match(/([0-9.]+)/);
            if (gpaMatch) {
                const minGpa = parseFloat(gpaMatch[1]);
                if (minGpa > gpaFilter) {
                    return false;
                }
            }
        }
        
        return true;
    });
    
    displayPrograms();
}

// View program details
function viewProgram(userId) {
    // Store the selected program and redirect to details page
    localStorage.setItem('viewingProgramUserId', userId);
    window.location.href = 'program-details.html';
}

// Event listeners
document.getElementById('division-filter').addEventListener('change', applyFilters);
document.getElementById('location-filter').addEventListener('change', applyFilters);
document.getElementById('gpa-filter').addEventListener('change', applyFilters);
document.getElementById('clear-filters').addEventListener('click', () => {
    document.getElementById('division-filter').value = '';
    document.getElementById('location-filter').value = '';
    document.getElementById('gpa-filter').value = '';
    applyFilters();
});

// Load programs on page load
loadPrograms();
