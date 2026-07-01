/**
 * JobShield AI - Main JavaScript
 */

(function () {
  'use strict';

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

  const predictForm = document.getElementById('predictForm');
  const analyzeBtn = document.getElementById('analyzeBtn');

  const modeCards = document.querySelectorAll('.mode-card');
  const modePanels = document.querySelectorAll('.mode-panel');

  modeCards.forEach(function (card) {
    card.addEventListener('click', function () {
      const selectedMode = this.dataset.mode;
      modeCards.forEach(function (item) {
        item.classList.toggle('active', item === card);
      });
      modePanels.forEach(function (panel) {
        panel.classList.toggle('active', panel.id === 'panel-' + selectedMode);
      });
    });
  });

  if (predictForm && analyzeBtn) {
    predictForm.addEventListener('submit', function (e) {
      const company = document.getElementById('company_name');
      const title = document.getElementById('job_title');
      const description = document.getElementById('description');
      const offerText = document.getElementById('offerText');
      const jobUrl = document.getElementById('jobUrl');
      const jobFile = document.getElementById('jobFile');
      const activeMode = document.querySelector('.mode-card.active');
      const selectedMode = activeMode ? activeMode.dataset.mode : 'advanced';

      let ready = true;
      let message = '';

      if (selectedMode === 'offer') {
        if (!offerText || !offerText.value.trim()) {
          ready = false;
          message = 'Please paste a job offer before submitting.';
        } else {
          company.value = 'Company not specified';
          title.value = 'Job Opportunity';
          description.value = offerText.value.trim();
          document.getElementById('email').value = '';
          document.getElementById('website').value = '';
          document.getElementById('salary').value = '';
          document.getElementById('location').value = '';
        }
      } else if (selectedMode === 'url') {
        if (!jobUrl || !jobUrl.value.trim()) {
          ready = false;
          message = 'Please paste a job URL before submitting.';
        } else {
          company.value = 'Company not specified';
          title.value = 'Job Opportunity';
          description.value = `Job URL provided: ${jobUrl.value.trim()}`;
          document.getElementById('email').value = '';
          document.getElementById('website').value = jobUrl.value.trim();
          document.getElementById('salary').value = '';
          document.getElementById('location').value = '';
        }
      } else if (selectedMode === 'upload') {
        if (!jobFile || !jobFile.value) {
          ready = false;
          message = 'Please choose a screenshot or PDF before submitting.';
        } else {
          company.value = 'Company not specified';
          title.value = 'Job Opportunity';
          description.value = `Uploaded file: ${jobFile.files[0].name}`;
          document.getElementById('email').value = '';
          document.getElementById('website').value = '';
          document.getElementById('salary').value = '';
          document.getElementById('location').value = '';
        }
      } else {
        if (!company.value.trim() || !title.value.trim() || !description.value.trim()) {
          ready = false;
          message = 'Please fill in the required manual fields.';
        }
      }

      if (!ready) {
        e.preventDefault();
        showValidationError(message);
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
    const container = predictForm ? predictForm : document.body;
    container.insertBefore(alert, container.firstChild);
  }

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

  document.querySelectorAll('.reason-card').forEach(function (card, i) {
    card.style.animationDelay = (i * 0.1) + 's';
  });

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
