import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import useAuthStore from '../store/authStore';
import useHouseholdStore from '../store/householdStore';
import ThemeToggle from './ThemeToggle';
import './Layout.css';

const Layout = () => {
  const { user, logout } = useAuthStore();
  const { currentHousehold } = useHouseholdStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="layout">
      <header className="header">
        <div className="header-inner">
          <div className="header-left">
            <h1 className="logo">RUMI</h1>
            {currentHousehold && (
              <span className="household-name">{currentHousehold.name}</span>
            )}
          </div>
          <div className="header-right">
            <span className="user-name">{user?.name}</span>
            <ThemeToggle />
            <button onClick={handleLogout} className="btn btn-danger btn-logout">
              LOGOUT
            </button>
          </div>
        </div>
      </header>

      <nav className="nav">
        <div className="nav-inner">
          <NavLink to="/dashboard" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            DASHBOARD
          </NavLink>
          <NavLink to="/expenses" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            EXPENSES
          </NavLink>
          <NavLink to="/balance" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            BALANCE
          </NavLink>
          <NavLink to="/settlements" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            SETTLEMENTS
          </NavLink>
          <NavLink to="/households" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            HOUSEHOLDS
          </NavLink>
          <NavLink to="/settings" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            SETTINGS
          </NavLink>
        </div>
      </nav>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
