// faq.js – Accordion functionality for FAQ page
document.querySelectorAll('.faq-question').forEach(q => {
    q.addEventListener('click', () => {
        const item = q.parentElement;
        const answer = item.querySelector('.faq-answer');
        const isOpen = item.classList.contains('active');
        // Close all other items (optional – keeps only one open)
        document.querySelectorAll('.faq-item').forEach(i => {
            i.classList.remove('active');
            i.querySelector('.faq-answer').classList.remove('open');
        });
        if (!isOpen) {
            item.classList.add('active');
            answer.classList.add('open');
        }
    });
});