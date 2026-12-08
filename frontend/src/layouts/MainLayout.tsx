import React from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { Home, UserCircle, Briefcase, Megaphone, Bot, Settings, Rocket, PanelLeftClose, PanelLeftOpen, Menu, X } from 'lucide-react';

const NAV = [
  { icon: <Home size={20} />, label: 'Início', path: '/' },
  { icon: <UserCircle size={20} />, label: 'Meu Perfil', path: '/perfil' },
  { icon: <Briefcase size={20} />, label: 'Vagas', path: '/vagas' },
  { icon: <Megaphone size={20} />, label: 'LinkedIn Copilot', path: '/linkedin-copilot' },
  { icon: <Bot size={20} />, label: 'Automação', path: '/automacao' },
  { icon: <Settings size={20} />, label: 'Configurações', path: '/configuracoes' },
];

// Desktop: the sidebar collapses to icons (remembered per browser). Phone: it is a drawer opened from the top bar.
const Sidebar = ({ collapsed, onToggle, mobileOpen, onClose }: { collapsed: boolean; onToggle: () => void; mobileOpen: boolean; onClose: () => void }) => (
  <>
    {mobileOpen && <div className="sidebar-backdrop" onClick={onClose} />}
    <aside className={`sidebar${collapsed ? ' collapsed' : ''}${mobileOpen ? ' open' : ''}`}>
      <div className="logo-area">
        <Rocket className="logo-icon" />
        <span className="logo-text">CareerOps <span style={{ color: 'var(--accent)', fontSize: '0.8rem' }}>v2</span></span>
        <button className="sidebar-close" onClick={onClose} aria-label="Fechar menu"><X size={20} /></button>
      </div>
      <nav className="nav-menu">
        {NAV.map((item) => (
          <div key={item.path} className="nav-item">
            <NavLink to={item.path} end={item.path === '/'} title={collapsed ? item.label : undefined} onClick={onClose}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              {item.icon}
              <span className="nav-label">{item.label}</span>
            </NavLink>
          </div>
        ))}
      </nav>
      <button className="nav-link sidebar-toggle" onClick={onToggle} title={collapsed ? 'Expandir menu' : 'Recolher menu'}>
        {collapsed ? <PanelLeftOpen size={20} /> : <PanelLeftClose size={20} />}
        <span className="nav-label">Recolher menu</span>
      </button>
    </aside>
  </>
);

const readCollapsed = () => {
  try { return localStorage.getItem('sidebarCollapsed') === '1'; } catch { return false; }
};

// The browser tab says where you are: "CareerOps · Início"
const pageName = (path: string) => NAV.find(i => i.path === '/' ? path === '/' : path.startsWith(i.path))?.label;

const MainLayout = () => {
  const { pathname } = useLocation();
  React.useEffect(() => {
    const page = pageName(pathname);
    document.title = page ? `CareerOps · ${page}` : 'CareerOps';
  }, [pathname]);
  const [collapsed, setCollapsed] = React.useState(readCollapsed);
  const [mobileOpen, setMobileOpen] = React.useState(false);
  const toggle = () => setCollapsed(c => {
    try { localStorage.setItem('sidebarCollapsed', c ? '0' : '1'); } catch { /* storage blocked: only this visit */ }
    return !c;
  });
  const currentLabel = pageName(pathname);
  return (
    <div className="app-container">
      <Sidebar collapsed={collapsed} onToggle={toggle} mobileOpen={mobileOpen} onClose={() => setMobileOpen(false)} />
      <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column' }}>
        <div className="mobile-topbar">
          <button onClick={() => setMobileOpen(true)} aria-label="Abrir menu"><Menu size={22} /></button>
          <Rocket size={18} className="logo-icon" />
          <span className="logo-text" style={{ fontSize: '1rem' }}>
            {currentLabel || 'CareerOps'}
          </span>
        </div>
        <main className="main-content" style={{ flex: 1, minWidth: 0, overflowX: 'hidden', display: 'flex', flexDirection: 'column' }}>
          <Outlet />
        </main>
        <nav className="mobile-bottom-nav" aria-label="Navegação rápida">
          {[NAV[0], NAV[4], NAV[2], NAV[3], NAV[1]].map((item) => (
            <NavLink key={item.path} to={item.path} end={item.path === '/'} className={({ isActive }) => (isActive ? 'active' : '')}>
              {item.icon}
              <span>{item.label.replace('Meu ', '').replace('LinkedIn ', '')}</span>
            </NavLink>
          ))}
        </nav>
      </div>
    </div>
  );
};

export default MainLayout;
