// ACMS Global JavaScript

// Password match validation for registration form
function validatePasswords(passwordId, confirmId, errorMessageId) {
    let password = document.getElementById(passwordId).value;
    let confirm = document.getElementById(confirmId).value;
    if (password !== confirm) {
        alert('Passwords do not match!');
        return false;
    }
    if (password.length < 6) {
        alert('Password must be at least 6 characters.');
        return false;
    }
    return true;
}

// Login form validation
function validateLogin(usernameId, passwordId) {
    let username = document.getElementById(usernameId).value;
    let password = document.getElementById(passwordId).value;
    if (!username || !password) {
        alert('Please fill in both fields.');
        return false;
    }
    return true;
}

// Auto-hide messages after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    let messages = document.querySelectorAll('.alert');
    messages.forEach(function(message) {
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.remove();
            }, 300);
        }, 5000);
    });
});

// Mobile navbar toggle
document.addEventListener('DOMContentLoaded', function() {
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }
});

// Back to Top Button
const backToTop = document.getElementById('backToTop');
if (backToTop) {
    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            backToTop.style.display = 'flex';
        } else {
            backToTop.style.display = 'none';
        }
    });
    backToTop.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}