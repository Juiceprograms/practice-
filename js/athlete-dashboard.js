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
        const profileResponse = await fetch(`${API_URL}/athlete/profile`, {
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
                    <a href="athlete-profile.html" class="text-electric hover:text-electric/80 font-bold uppercase tracking-wider">Create Profile</a>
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
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Sport</p>
                <p class="text-white font-bold">${profile.sport}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Position</p>
                <p class="text-white font-bold">${profile.position}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">High School</p>
                <p class="text-white font-bold">${profile.high_school}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Graduation Year</p>
                <p class="text-white font-bold">${profile.graduation_year}</p>
            </div>
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">GPA</p>
                <p class="text-white font-bold">${profile.gpa}</p>
            </div>
            ${profile.height ? `
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Height</p>
                <p class="text-white font-bold">${profile.height}</p>
            </div>
            ` : ''}
            ${profile.weight ? `
            <div>
                <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Weight</p>
                <p class="text-white font-bold">${profile.weight}</p>
            </div>
            ` : ''}
        </div>
        ${profile.style_of_play ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Style of Play</p>
            <p class="text-white">${profile.style_of_play}</p>
        </div>
        ` : ''}
        ${profile.best_way_to_learn ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Best Way to Learn</p>
            <p class="text-white">${profile.best_way_to_learn}</p>
        </div>
        ` : ''}
        ${profile.stats ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Stats</p>
            <p class="text-white">${profile.stats}</p>
        </div>
        ` : ''}
        ${profile.bio ? `
        <div class="mt-4">
            <p class="text-gray-400 text-xs uppercase tracking-wider mb-1">Bio</p>
            <p class="text-white">${profile.bio}</p>
        </div>
        ` : ''}
    `;
}

// Load dashboard on page load
loadDashboard();