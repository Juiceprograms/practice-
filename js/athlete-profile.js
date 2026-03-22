// Get backend URL
const BACKEND_URL = 'https://college-scout-hub-1.preview.emergentagent.com';
const API_URL = `${BACKEND_URL}/api`;

// Check authentication
const token = localStorage.getItem('token');
if (!token) {
    window.location.href = 'auth.html';
}

// Profile form submission
const profileForm = document.getElementById('profile-form');
const errorMsg = document.getElementById('error-message');
const submitBtn = document.getElementById('submit-btn');

profileForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // Clear previous errors
    errorMsg.classList.add('hidden');
    errorMsg.textContent = '';
    
    // Get form data
    const profileData = {
        sport: document.getElementById('sport').value,
        position: document.getElementById('position').value,
        high_school: document.getElementById('high_school').value,
        graduation_year: parseInt(document.getElementById('graduation_year').value),
        gpa: parseFloat(document.getElementById('gpa').value),
        height: document.getElementById('height').value || '',
        weight: document.getElementById('weight').value || '',
        style_of_play: document.getElementById('style_of_play').value || '',
        best_way_to_learn: document.getElementById('best_way_to_learn').value || '',
        stats: document.getElementById('stats').value || '',
        bio: document.getElementById('bio').value || ''
    };
    
    // Disable submit button and show loading
    submitBtn.disabled = true;
    const originalContent = submitBtn.innerHTML;
    submitBtn.innerHTML = '<div class="spinner"></div><span>Creating...</span>';
    
    try {
        const response = await fetch(`${API_URL}/athlete/profile`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(profileData)
        });
        
        if (response.ok) {
            console.log('Profile created successfully');
            // Redirect to dashboard
            window.location.href = 'athlete-dashboard.html';
        } else {
            const data = await response.json();
            errorMsg.textContent = data.detail || 'Failed to create profile. Please try again.';
            errorMsg.classList.remove('hidden');
        }
    } catch (error) {
        console.error('Profile creation error:', error);
        errorMsg.textContent = 'An error occurred. Please try again.';
        errorMsg.classList.remove('hidden');
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalContent;
        lucide.createIcons();
    }
});