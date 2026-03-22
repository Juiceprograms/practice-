// Get backend URL from environment or fallback
const BACKEND_URL = 'https://college-scout-hub-1.preview.emergentagent.com';
const API_URL = `${BACKEND_URL}/api`;

// Navbar scroll effect
window.addEventListener('scroll', () => {
    const navbar = document.getElementById('navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
});

// Mobile menu toggle
const mobileMenuBtn = document.getElementById('mobile-menu-btn');
const mobileMenu = document.getElementById('mobile-menu');

if (mobileMenuBtn && mobileMenu) {
    mobileMenuBtn.addEventListener('click', () => {
        mobileMenu.classList.toggle('hidden');
        // Re-initialize icons after DOM change
        lucide.createIcons();
    });
}

// Check if user is already logged in and update nav
window.addEventListener('DOMContentLoaded', async () => {
    const token = localStorage.getItem('token');
    if (token) {
        try {
            const response = await fetch(`${API_URL}/auth/me`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
            
            if (response.ok) {
                const user = await response.json();
                // Update nav to show user is logged in
                const navButtons = document.getElementById('nav-buttons');
                if (navButtons) {
                    navButtons.innerHTML = `
                        <span class="text-gray-400 text-sm">${user.name}</span>
                        <button onclick="window.location.href='${user.role}-dashboard.html'" class="bg-electric hover:bg-electric/90 text-white font-bold uppercase tracking-wider px-6 py-2 rounded-sm">
                            Dashboard
                        </button>
                        <button onclick="localStorage.removeItem('token'); window.location.reload();" class="border border-white/20 hover:border-white/40 text-white font-bold uppercase tracking-wider px-4 py-2 rounded-sm">
                            Logout
                        </button>
                    `;
                }
            }
        } catch (error) {
            console.error('Auth check error:', error);
        }
    }
});

async function verifyAndRedirect() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = 'auth.html';
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/auth/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            const user = await response.json();
            if (user.profile_complete) {
                window.location.href = `${user.role}-dashboard.html`;
            } else {
                window.location.href = `${user.role}-profile.html`;
            }
        } else {
            localStorage.removeItem('token');
            window.location.href = 'auth.html';
        }
    } catch (error) {
        console.error('Verification error:', error);
        window.location.href = 'auth.html';
    }
}