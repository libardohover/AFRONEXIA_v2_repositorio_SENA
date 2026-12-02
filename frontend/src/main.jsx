import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';

// Si una foto externa no carga, se muestra una ilustración de la marca en lugar del texto alternativo.
window.addEventListener('error', (e) => {
  const el = e.target;
  if (el instanceof HTMLImageElement && !el.dataset.respaldo && !el.classList.contains('navbar-logo-img')) {
    el.dataset.respaldo = '1';
    el.classList.add('img-respaldo');
    el.src = '/img-respaldo.svg';
  }
}, true);

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);