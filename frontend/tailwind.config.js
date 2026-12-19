/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        navy: { 50:'#eef4f8',100:'#d9e6ef',600:'#1b4f72',700:'#143a56',800:'#0f2d44',900:'#0a2133',950:'#071826' },
        teal2: { 50:'#e6f4f3',100:'#cce8e5',500:'#14919b',600:'#0f766e',700:'#115e59' },
      },
      fontFamily: { sans: ['Inter','ui-sans-system','system-ui','Segoe UI','Roboto','sans-serif'] },
      boxShadow: { card: '0 1px 3px rgba(10,33,51,.08), 0 4px 14px rgba(10,33,51,.05)' },
    },
  },
  plugins: [],
};
