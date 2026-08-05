document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-message');
    if (flashMessages.length > 0) {
        setTimeout(function() {
            flashMessages.forEach(function(msg) {
                msg.style.opacity = '0';
                setTimeout(() => { msg.style.display = 'none'; }, 500);
            });
        }, 5000);
    }

    // Basic form validation for resume upload
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            if (this.files.length > 0) {
                const file = this.files[0];
                if (file.type !== 'application/pdf') {
                    alert('Only PDF files are allowed.');
                    this.value = ''; // clear input
                } else if (file.size > 5 * 1024 * 1024) {
                    alert('File size must be under 5MB.');
                    this.value = '';
                }
            }
        });
    });
});
