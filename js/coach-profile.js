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
        college: document.getElementById('college').value,
        sport: document.getElementById('sport').value,
        program_level: document.getElementById('program_level').value,
        title: document.getElementById('title').value,
        contact_phone: document.getElementById('contact_phone').value || '',
        style_of_play: document.getElementById('style_of_play').value,
        style_of_coaching: document.getElementById('style_of_coaching').value,
        program_description: document.getElementById('program_description').value
    };
    
    // Disable submit button and show loading
    submitBtn.disabled = true;
    const originalContent = submitBtn.innerHTML;
    submitBtn.innerHTML = '<div class="spinner"></div><span>Creating...</span>';
    
    try {
        const response = await fetch(`${API_URL}/coach/profile`, {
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
            window.location.href = 'coach-dashboard.html';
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