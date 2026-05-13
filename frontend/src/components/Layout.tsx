import { Link, useLocation, Outlet } from 'react-router-dom';

export default function Layout() {
  const location = useLocation();
  const isDashboard = location.pathname.startsWith('/dashboard');

  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="header-content">
          <Link to="/" className="app-logo">
            DJ Request
          </Link>
          {isDashboard && (
            <nav className="nav-links">
              <Link
                to="/dashboard"
                className={location.pathname === '/dashboard' ? 'active' : ''}
              >
                Requests
              </Link>
              <Link
                to="/dashboard/settings"
                className={location.pathname === '/dashboard/settings' ? 'active' : ''}
              >
                Settings
              </Link>
            </nav>
          )}
        </div>
      </header>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  );
}
