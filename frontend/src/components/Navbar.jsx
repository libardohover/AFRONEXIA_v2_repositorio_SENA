import React, { useEffect, useState } from 'react';

const ENLACES = [
  ['explorador', 'Explorar'],
  ['memoria', 'Memoria'],
  ['agenda', 'Agenda'],
  ['emprendimientos', 'Emprendimientos'],
  ['rutas', 'Rutas'],
  ['experiencias', 'Experiencias'],
];

export default function Navbar({ activeTab, setActiveTab, user, onLogout }) {
  // En pantallas angostas el menú se pliega detrás de un botón.
  const [abierto, setAbierto] = useState(false);

  const ir = (tab) => { setActiveTab(tab); setAbierto(false); };

  useEffect(() => {
    if (!abierto) return undefined;
    const alEscape = (e) => { if (e.key === 'Escape') setAbierto(false); };
    window.addEventListener('keydown', alEscape);
    return () => window.removeEventListener('keydown', alEscape);
  }, [abierto]);

  const clase = (tab) => (activeTab === tab ? 'nav-btn-oficial active-tab' : 'nav-btn-oficial');

  return (
    <header className={abierto ? 'navbar-oficial menu-abierto' : 'navbar-oficial'}>
      <div className="nav-container-oficial">
        <button type="button" className="nav-logo-oficial" onClick={() => ir('inicio')} aria-label="AFRONEXIA, ir al inicio">
          <img
            src="/logo_afronexia.png"
            alt=""
            className="navbar-logo-img"
            onError={(e) => { e.target.style.display = 'none'; }}
          />
          <span className="logo-texto">AFRONEXIA</span>
        </button>

        <button
          type="button"
          className="nav-menu-toggle"
          aria-expanded={abierto}
          aria-controls="menu-principal"
          onClick={() => setAbierto((v) => !v)}
        >
          <span className="nav-menu-icono" aria-hidden="true"><span /><span /><span /></span>
          {abierto ? 'Cerrar' : 'Menú'}
        </button>

        <nav id="menu-principal" className="nav-links-oficial" aria-label="Menú principal">
          {ENLACES.map(([tab, texto]) => (
            <button key={tab} type="button" className={clase(tab)} aria-current={activeTab === tab ? 'page' : undefined} onClick={() => ir(tab)}>{texto}</button>
          ))}

          <button type="button" className={activeTab === 'asistente' ? 'btn-ia-pill active-ia' : 'btn-ia-pill'} aria-current={activeTab === 'asistente' ? 'page' : undefined} onClick={() => ir('asistente')}>
            🌿 Asistente IA
          </button>

          {user ? (
            <>
              {['administrador', 'gestor_cultural'].includes(user.rol) && (
                <button type="button" className={clase('admin')} onClick={() => ir('admin')}>Panel</button>
              )}
              <span className="user-nav-badge">👤 {user.nombre} ({user.rol})</span>
              <button type="button" className="nav-btn-oficial text-danger" onClick={() => { setAbierto(false); onLogout(); }}>Salir</button>
            </>
          ) : (
            <button type="button" className={clase('login')} onClick={() => ir('login')}>Ingresar</button>
          )}
        </nav>
      </div>
    </header>
  );
}
