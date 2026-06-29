/**
 * AI Job Scam Detector - Main JavaScript
 */

(function () {
  'use strict';

  // Dark mode toggle
  const themeToggle = document.getElementById('themeToggle');
  const html = document.documentElement;
  const savedTheme = localStorage.getItem('theme') || 'light';

  html.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const current = html.getAttribute('data-theme');
      const next = current === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      updateThemeIcon(next);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeToggle) return;
    const icon = themeToggle.querySelector('i');
    if (icon) {
      icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
    }
  }

  // Form loading state
  const predictForm = document.getElementById('predictForm');
  const analyzeBtn = document.getElementById('analyzeBtn');

  if (predictForm && analyzeBtn) {
    predictForm.addEventListener('submit', function (e) {
      const company = document.getElementById('company_name');
      const title = document.getElementById('job_title');
      const description = document.getElementById('description');

      if (!company.value.trim() || !title.value.trim() || !description.value.trim()) {
        e.preventDefault();
        showValidationError('Please fill in all required fields.');
        return;
      }

      if (description.value.trim().length < 20) {
        e.preventDefault();
        showValidationError('Job description must be at least 20 characters.');
        return;
      }

      const btnText = analyzeBtn.querySelector('.btn-text');
      const btnLoading = analyzeBtn.querySelector('.btn-loading');

      if (btnText && btnLoading) {
        btnText.classList.add('d-none');
        btnLoading.classList.remove('d-none');
        analyzeBtn.disabled = true;
      }
    });
  }

  function showValidationError(message) {
    const existing = document.querySelector('.validation-alert');
    if (existing) existing.remove();

    const alert = document.createElement('div');
    alert.className = 'alert alert-warning alert-dismissible fade show validation-alert mt-3';
    alert.innerHTML =
      message +
      '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>';
    predictForm.insertBefore(alert, predictForm.firstChild);
  }

  // Typing animation for hero title
  const typingEl = document.querySelector('.typing-text');
  if (typingEl && typingEl.dataset.text) {
    const fullText = typingEl.dataset.text;
    let index = 0;
    typingEl.textContent = '';

    function typeChar() {
      if (index < fullText.length) {
        typingEl.textContent += fullText.charAt(index);
        index++;
        setTimeout(typeChar, 50);
      } else {
        typingEl.classList.remove('typing-text');
      }
    }

    setTimeout(typeChar, 500);
  }

  // Confidence meter animation on result page
  const confidenceMeter = document.querySelector('.confidence-meter');
  const confidenceBar = document.querySelector('.confidence-progress .progress-bar');

  if (confidenceMeter) {
    const valueEl = confidenceMeter.querySelector('.confidence-value');
    const target = parseFloat(valueEl.textContent) || 0;

    confidenceMeter.style.setProperty('--conf', '0');
    let current = 0;
    const interval = setInterval(function () {
      current += 1;
      if (current >= target) {
        current = target;
        clearInterval(interval);
      }
      confidenceMeter.style.setProperty('--conf', current);
    }, 15);
  }

  if (confidenceBar) {
    const width = confidenceBar.style.width;
    confidenceBar.style.width = '0%';
    setTimeout(function () {
      confidenceBar.style.width = width;
    }, 300);
  }

  // Stagger reason card animations
  document.querySelectorAll('.reason-card').forEach(function (card, i) {
    card.style.animationDelay = (i * 0.1) + 's';
  });

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
    anchor.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });
})();
