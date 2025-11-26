/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['var(--font-inter)', 'sans-serif'],
        heading: ['var(--font-poppins)', 'sans-serif'],
      },
      colors: {
        primary: {
          DEFAULT: '#4CAF50',
          dark: '#45a049',
        },
        secondary: {
          DEFAULT: '#A5D6A7',
          dark: '#81c784',
        },
        background: '#F5F5F5',
        card: '#FFFFFF',
        text: {
          primary: '#212121',
          secondary: '#757575',
        },
        warning: '#FF9800',
        success: '#4CAF50',
      },
      boxShadow: {
        card: '0 2px 8px rgba(0, 0, 0, 0.08)',
        button: '0 4px 12px rgba(76, 175, 80, 0.3)',
      },
      borderRadius: {
        button: '12px',
        card: '16px',
      },
      transitionProperty: {
        'colors-shadow': 'color, background-color, border-color, box-shadow',
      },
    },
  },
  plugins: [],
}

