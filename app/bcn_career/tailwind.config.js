// Tailwind settings for the career app. deploy/build_css.sh turns static/css/input.css into
// static/css/app.css (not in git), scanning the files below for class names.
// Brand guide: green-led on white. Navy text, dark green primary, light green secondary,
// gold only for small accents, blue and brown sparingly.
module.exports = {
  content: [
    './templates/**/*.html',
    './*/templates/**/*.html',
    './static/js/**/*.js',
    './core/**/*.py',
    './talent/**/*.py',
  ],
  theme: {
    extend: {
      colors: {
        bcn: {
          navy: '#032742',
          green: '#1f7b44',
          'green-dark': '#17613a',
          leaf: '#65bc46',
          gold: '#f2af32',
          blue: '#0579ac',
          brown: '#75441b',
          bg: '#f5f7f6',
          line: '#d9e2dd',
          muted: '#4a5d6c',
        },
      },
      // Free stand-ins for the brand fonts (Grift, Aktiv Grotesk Extended); the font link is in templates/base.html
      fontFamily: {
        sans: ['Archivo', 'system-ui', 'sans-serif'],
        heading: ['Outfit', 'Archivo', 'sans-serif'],
      },
    },
  },
};
