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

// Load user data and profile
async function loadDashboard() {
    try {
        // Get user info
        const userResponse = await fetch(`${API_URL}/auth/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (!userResponse.ok) {
            localStorage.removeItem('token');
            window.location.href = 'auth.html';
            return;
        }
        
        const user = await userResponse.json();
        document.getElementById('user-name').textContent = user.name;
        document.getElementById('welcome-name').textContent = user.name.split(' ')[0];
        
        // Load profile
        const profileResponse = await fetch(`${API_URL}/coach/profile`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (profileResponse.ok) {
            const profile = await profileResponse.json();
            displayProfile(profile);
        } else {
            // No profile found
            document.getElementById('profile-content').innerHTML = `
                <div class="text-center py-8">
                    <p class="text-gray-400 mb-4">No profile found</p>
                    <a href="coach-profile.html" class="text-electric hover:text-electric/80 font-bold uppercase tracking-wider">Create Profile</a>
                </div>
            `;
        }
    } catch (error) {
        console.error('Dashboard load error:', error);
    }
}

function displayProfile(profile) {
    const profileContent = document.getElementById('profile-content');
    profileContent.innerHTML = `
        <div class="grid md:grid-cols-2 gap-4">
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Current Team/School</p>
                <p class="text-white font-bold">${profile.college}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Sport</p>
                <p class="text-white font-bold">${profile.sport}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Program Level</p>
                <p class="text-white font-bold">${profile.program_level}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Your Title</p>
                <p class="text-white font-bold">${profile.title}</p>
            </div>
            ${profile.contact_phone ? `
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Contact Phone</p>
                <p class="text-white font-bold">${profile.contact_phone}</p>
            </div>
            ` : ''}
        </div>
        ${profile.program_description ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Last Year Team Stats</p>
            <p class="text-white">${profile.program_description}</p>
        </div>
        ` : ''}
        ${profile.style_of_play ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Teaching & Development Approach</p>
            <p class="text-white">${profile.style_of_play}</p>
        </div>
        ` : ''}
        ${profile.style_of_coaching ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Coaching Style</p>
            <p class="text-white">${profile.style_of_coaching}</p>
        </div>
        ` : ''}
    `;
}

// Load dashboard on page load
loadDashboard();