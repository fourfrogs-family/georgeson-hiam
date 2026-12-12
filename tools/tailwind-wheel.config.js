// Rebuild (from the repo root): npx tailwindcss@3.4.17 -c tools/tailwind-wheel.config.js -i tools/tailwind-in.css -o vendor/tailwind-wheel.css --minify
module.exports = Object.assign({
      theme: {
        extend: {
          colors: {
            parchment: '#f8f5ee',
            paper: '#FFFFFF',
            ink: '#2a1a2c',
            muted: '#4a4250',
            hairline: '#e4dccf',
            georgeson: '#3B5B8C',
            rosenow: '#7A3E5C',
            hiam: '#2E5E4E',
            berg: '#8C5A2B',
          },
          fontFamily: {
            serif: ['"Playfair Display"', 'Georgia', 'serif'],
            sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
          }
        }
      }
    }, {content: ['wheel.html', 'pictures.js', 'pictures-web.js', 'brand.js']});
