// package.json
{
  "name": "downlabs-website",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "jest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-helmet-async": "^1.3.0",
    "react-router-dom": "^6.22.0",
    "react-hook-form": "^7.45.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.14",
    "jest": "^29.7.0",
    "@testing-library/react": "^14.0.0",
    "@testing-library/jest-dom": "^6.2.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.31",
    "vite": "^5.2.0"
  },
  "jest": {
    "testEnvironment": "jsdom",
    "setupFilesAfterEnv": [
      "<rootDir>/jest.setup.js"
    ],
    "moduleNameMapper": {
      "^.+\\.(css|scss|sass)$": "identity-obj-proxy"
    }
  }
}

// vite.config.js
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    open: true
  }
});

// tailwind.config.js
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        primary: "#000000",
        accent: "#D4AF37"
      },
      fontFamily: {
        heading: ["Playfair Display", "serif"],
        body: ["Inter", "sans-serif"]
      }
    }
  },
  plugins: []
};

// postcss.config.js
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {}
  }
};

// index.html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <link rel="icon" href="/favicon.svg" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Downlabs – AI‑Driven Software House</title>
  <meta name="description" content="Premium AI‑focused software house delivering agentic and generative AI solutions." />
  <meta property="og:title" content="Downlabs – AI‑Driven Software House" />
  <meta property="og:description" content="Premium AI‑focused software house delivering agentic and generative AI solutions." />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="https://downlabs.com" />
  <meta property="og:image" content="/og-image.jpg" />
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXX"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-XXXXXXX');
  </script>
</head>
<body class="bg-primary text-white font-body">
  <div id="root"></div>
</body>
</html>

// src/main.jsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';
import { BrowserRouter } from 'react-router-dom';
import { HelmetProvider } from 'react-helmet-async';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <HelmetProvider>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </HelmetProvider>
  </React.StrictMode>
);

// src/index.css
@tailwind base;
@tailwind components;
@tailwind utilities;

html, body, #root {
  height: 100%;
}

// src/App.jsx
import React, { Suspense, lazy } from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import ScrollToTop from './components/ScrollToTop';

const Home = lazy(() => import('./pages/Home'));
const About = lazy(() => import('./pages/About'));
const Products = lazy(() => import('./pages/Products'));
const Projects = lazy(() => import('./pages/Projects'));
const Contact = lazy(() => import('./pages/Contact'));

function App() {
  return (
    <>
      <Navbar />
      <ScrollToTop />
      <main className="flex-grow">
        <Suspense fallback={<div className="flex items-center justify-center h-64">Loading...</div>}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/about" element={<About />} />
            <Route path="/products/*" element={<Products />} />
            <Route path="/projects" element={<Projects />} />
            <Route path="/contact" element={<Contact />} />
          </Routes>
        </Suspense>
      </main>
      <Footer />
    </>
  );
}

export default App;

// src/components/ScrollToTop.jsx
import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

export default function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [pathname]);
  return null;
}

// src/components/Navbar.jsx
import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { Bars3Icon, XMarkIcon } from '@heroicons/react/24/outline';

const links = [
  { to: '/', label: 'Home' },
  { to: '/about', label: 'About' },
  { to: '/products', label: 'Products' },
  { to: '/projects', label: 'Projects' },
  { to: '/contact', label: 'Contact' }
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 bg-primary bg-opacity-90 backdrop-blur-sm">
      <nav className="max-w-7xl mx-auto flex items-center justify-between p-4">
        <NavLink to="/" className="text-2xl font-heading text-accent">
          Downlabs
        </NavLink>
        <div className="hidden md:flex space-x-6">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                `text-base hover:text-accent transition-colors ${
                  isActive ? 'text-accent' : ''
                }`
              }
            >
              {link.label}
            </NavLink>
          ))}
        </div>
        <button
          className="md:hidden p-2 focus:outline-none"
          onClick={() => setOpen(!open)}
          aria-label="Toggle menu"
        >
          {open ? (
            <XMarkIcon className="h-6 w-6 text-accent" />
          ) : (
            <Bars3Icon className="h-6 w-6 text-accent" />
          )}
        </button>
      </nav>
      {open && (
        <div className="md:hidden bg-primary bg-opacity-95">
          <div className="flex flex-col space-y-4 p-4">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `text-lg hover:text-accent transition-colors ${
                    isActive ? 'text-accent' : ''
                  }`
                }
                onClick={() => setOpen(false)}
              >
                {link.label}
              </NavLink>
            ))}
          </div>
        </div>
      )}
    </header>
  );
}

// src/components/Footer.jsx
export default function Footer() {
  return (
    <footer className="bg-primary text-gray-400 py-8">
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6 px-4">
        <div>
          <h3 className="text-accent font-heading text-lg mb-2">Downlabs</h3>
          <p className="text-sm">
            Premium AI‑driven software house delivering agentic and generative AI solutions.
          </p>
        </div>
        <div>
          <h4 className="text-accent font-heading mb-2">Quick Links</h4>
          <ul className="space-y-1 text-sm">
            <li><a href="/" className="hover:text-accent">Home</a></li>
            <li><a href="/about" className="hover:text-accent">About</a></li>
            <li><a href="/products" className="hover:text-accent">Products</a></li>
            <li><a href="/projects" className="hover:text-accent">Projects</a></li>
            <li><a href="/contact" className="hover:text-accent">Contact</a></li>
          </ul>
        </div>
        <div>
          <h4 className="text-accent font-heading mb-2">Contact</h4>
          <p className="text-sm">Phone: 0300 000000</p>
          <p className="text-sm">Email: 70174888@student.uol.edu.pk</p>
          <div className="flex space-x-3 mt-2">
            <a href="#" aria-label="LinkedIn" className="hover:text-accent">
              <svg className="h-5 w-5 fill-current" viewBox="0 0 24 24"><path d="M19 0h-14c-2.761..."/></svg>
            </a>
            <a href="#" aria-label="Twitter" className="hover:text-accent">
              <svg className="h-5 w-5 fill-current" viewBox="0 0 24 24"><path d="M24 4.557c-.883..."/></svg>
            </a>
          </div>
        </div>
      </div>
      <div className="border-t border-gray-700 mt-6 pt-4 text-center text-xs">
        © {new Date().getFullYear()} Downlabs. All rights reserved.
      </div>
    </footer>
  );
}

// src/components/Hero.jsx
export default function Hero() {
  return (
    <section className="relative h-screen bg-cover bg-center flex items-center justify-center"
      style={{ backgroundImage: "url('https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1600&q=80')" }}>
      <div className="absolute inset-0 bg-black opacity-60"></div>
      <div className="relative text-center max-w-2xl px-4">
        <h1 className="text-4xl md:text-6xl font-heading text-accent mb-4">
          AI‑Powered Solutions for the Future
        </h1>
        <p className="text-lg md:text-xl text-gray-200 mb-6">
          Empowering businesses with agentic and generative AI technologies.
        </p>
        <a href="/contact" className="inline-block bg-accent text-primary font-medium py-3 px-6 rounded hover:bg-white transition-colors">
          Request a Demo
        </a>
      </div>
    </section>
  );
}

// src/components/ProductCard.jsx
export default function ProductCard({ title, description, image, link }) {
  return (
    <div className="bg-gray-900 rounded-lg overflow-hidden shadow-lg hover:shadow-2xl transition-shadow">
      <img src={image} alt={title} className="w-full h-48 object-cover" loading="lazy" />
      <div className="p-4">
        <h3 className="text-xl font-heading text-accent mb-2">{title}</h3>
        <p className="text-sm text-gray-300 mb-4">{description}</p>
        <a href={link} className="inline-block bg-accent text-primary py-2 px-4 rounded hover:bg-white transition-colors">
          Learn More / Demo
        </a>
      </div>
    </div>
  );
}

// src/components/ContactForm.jsx
import { useForm } from 'react-hook-form';
import { useState } from 'react';

export default function ContactForm() {
  const { register, handleSubmit, formState: { errors }, reset } = useForm();
  const [status, setStatus] = useState(null);

  const onSubmit = async (data