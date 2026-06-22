console.log("Mobile Store Website Loaded");

// Category Filter Button Functionality
document.addEventListener('DOMContentLoaded', function() {
  const filterButtons = document.querySelectorAll('.filter-btn');
  
  filterButtons.forEach(button => {
    button.addEventListener('click', function(e) {
      e.preventDefault();
      
      // Remove active class from all buttons
      filterButtons.forEach(btn => btn.classList.remove('active'));
      
      // Add active class to clicked button
      this.classList.add('active');
      
      // Get the filter text
      const filterText = this.textContent.trim();
      console.log('Filter selected:', filterText);
      
      // Here you can add logic to filter products by category
      // For now, it's just handling the UI interaction
    });
  });
  
  // Search form submit handler
  const searchForm = document.querySelector('.search-filters-section form');
  if (searchForm) {
    searchForm.addEventListener('submit', function(e) {
      // Form will submit normally with GET request to /search/
      console.log('Search form submitted');
    });
  }
});
// Mobile touch optimization
document.addEventListener('DOMContentLoaded', function() {
    // Remove hover effects on touch devices
    if ('ontouchstart' in window) {
        document.body.classList.add('touch-device');
    }
    
    // Improve button feedback on mobile
    const allButtons = document.querySelectorAll('button, .btn, .filter-btn');
    allButtons.forEach(button => {
        button.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.97)';
        });
        button.addEventListener('touchend', function() {
            this.style.transform = '';
        });
    });
    
    // Prevent double-tap zoom on buttons
    const interactiveElements = document.querySelectorAll('button, .btn, a, .filter-btn');
    interactiveElements.forEach(el => {
        el.addEventListener('touchstart', (e) => {
            if (e.target.closest('button, .btn, a, .filter-btn')) {
                e.preventDefault();
                // Trigger click after a tiny delay
                setTimeout(() => {
                    e.target.click();
                }, 10);
            }
        });
    });
});

// Fix for iOS input zoom
const inputs = document.querySelectorAll('input, select, textarea');
inputs.forEach(input => {
    input.addEventListener('focus', () => {
        input.style.fontSize = '16px';
    });
});
function toggleFavorite(postId, button) {

    fetch('/toggle-favorite/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({
            post_id: postId
        })
    })
    .then(response => response.json())
    .then(data => {

        const icon = button.querySelector('i');

        if (data.status === "added") {

            icon.classList.remove('far');
            icon.classList.add('fas');

            showToast("Added to favorites");

        }

        else if (data.status === "removed") {

            icon.classList.remove('fas');
            icon.classList.add('far');

            showToast("Removed from favorites");

        }

    });

}


function getCSRFToken() {

    let cookieValue = null;

    if (document.cookie && document.cookie !== '') {

        const cookies = document.cookie.split(';');

        for (let i = 0; i < cookies.length; i++) {

            const cookie = cookies[i].trim();

            if (cookie.substring(0, 10) === 'csrftoken=') {

                cookieValue = decodeURIComponent(
                    cookie.substring(10)
                );

                break;

            }

        }

    }

    return cookieValue;

}


function showToast(message) {

    let toast = document.createElement("div");

    toast.className = "toast-message show";

    toast.innerHTML = message;

    document.body.appendChild(toast);

    setTimeout(() => {

        toast.remove();

    }, 2000);

}