document.addEventListener('DOMContentLoaded', () => {
  highlightActiveNav();
  setupRevealAnimations();
  enhanceCards();
  createAccentOrbs();
});

function highlightActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link, .nav-cart').forEach((link) => {
    const href = link.getAttribute('href');
    if (!href) return;
    if (href !== '/' && path.startsWith(href)) {
      link.classList.add('active');
    } else if (href === path) {
      link.classList.add('active');
    }
  });
}

function setupRevealAnimations() {
  const selectors = [
    '.hero-feature', '.experience-card', '.item-card', '.menu-card', '.order-card',
    '.detail-section', '.summary-card', '.section-block', '.cart-banner',
    '.checkout-banner', '.orders-banner', '.confirm-card', '.cat-pill', '.filter-pill'
  ];

  const elements = document.querySelectorAll(selectors.join(','));
  elements.forEach((el, index) => {
    el.classList.add('reveal-on-scroll');
    el.style.transitionDelay = `${Math.min(index * 40, 240)}ms`;
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.14 });

  elements.forEach((el) => observer.observe(el));
}

function enhanceCards() {
  document.querySelectorAll('.item-card, .menu-card, .experience-card, .hero-feature').forEach((card) => {
    card.addEventListener('mousemove', (event) => {
      if (window.innerWidth < 900) return;
      const rect = card.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      const rotateY = ((x / rect.width) - 0.5) * 7;
      const rotateX = (0.5 - (y / rect.height)) * 7;
      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-4px)`;
    });

    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
    });
  });
}

function createAccentOrbs() {
  if (window.innerWidth < 768) return;
  const orbCount = 6;
  for (let i = 0; i < orbCount; i += 1) {
    const orb = document.createElement('span');
    orb.className = 'page-accent-orb';
    orb.style.left = `${8 + Math.random() * 84}%`;
    orb.style.top = `${18 + Math.random() * 72}%`;
    orb.style.background = i % 2 === 0
      ? 'radial-gradient(circle, rgba(255,122,24,0.9), rgba(255,122,24,0.15))'
      : 'radial-gradient(circle, rgba(124,77,255,0.9), rgba(124,77,255,0.15))';
    orb.style.animationDuration = `${9 + Math.random() * 8}s`;
    orb.style.animationDelay = `${Math.random() * 3}s`;
    document.body.appendChild(orb);
  }
}