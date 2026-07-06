/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        holmes: {
          light: { bg: '#f3f4f6', text: '#111827', sidebar: '#ffffff', accent: '#9333ea' },
          dark: { bg: '#141517', text: '#C1C2C5', sidebar: '#1a1b1e', accent: '#a855f7' }
        }
      }
    },
  },
  plugins: [],
}