// Everything Banks may need to change without touching a page lives here.
// An empty link hides its button (or falls back to email), so nothing points nowhere.

export const site = {
  name: 'Black Catalyst Network',
  url: 'https://blackcatalystnetwork.ca',
  email: 'info@blackcatalystnetwork.ca',
  city: 'Calgary, Alberta',
  bebc: 'B8001',
  careerApp: 'https://careers.blackcatalystnetwork.ca',
  resumeTemplate: 'https://careers.blackcatalystnetwork.ca/careers/resume-template/',

  // TODO(Banks): paste these in when ready.
  bookingUrl: '', // Google Calendar Appointment Schedule link
  newsletterUrl: '', // Kit sign-up form link
  social: {
    linkedin: 'https://www.linkedin.com/company/black-catalyst-network/', // Banks, 2026-10-24
    facebook: 'https://www.facebook.com/Blackcatalystnetwork', // Banks, 2026-10-24
    x: 'https://x.com/blackcatalystIn', // Banks, 2026-10-24
    instagram: 'https://www.instagram.com/blackcatalystnetwork', // Banks, 2026-10-24
    youtube: 'https://www.youtube.com/@BlackCatalystNetwork', // Banks, 2026-10-24 (channel UC8gldfwmjSV3zVTc_AdBaRA)
  },
};

export const nav = [
  { href: '/our-story/', label: 'Our Story' },
  { href: '/programs/', label: 'Programs & Pricing' },
  { href: '/employers/', label: 'For Employers' },
  { href: '/resources/', label: 'Resources' },
  { href: '/contact/', label: 'Contact' },
];

export const mailto = (subject: string) =>
  `mailto:${site.email}?subject=${encodeURIComponent(subject)}`;
