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
  acceleratorCheckoutUrl: '', // Stripe Payment Link for the $200 USD Accelerator
  social: {
    linkedin: '',
    x: '',
    instagram: '',
    youtube: '',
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
