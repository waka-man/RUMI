import { NavLink, Outlet } from 'react-router-dom';
import './Settings.css';

const SettingsLayout = () => {
  return (
    <div className="settings-container">
      <div className="settings-header">
        <h1>Settings</h1>
        <p>Manage your account settings and preferences</p>
      </div>

      <div className="settings-layout">
        <nav className="settings-nav">
          <h2>Settings</h2>
          <ul className="settings-nav-list">
            <li className="settings-nav-item">
              <NavLink 
                to="/settings/profile" 
                className={({ isActive }) => 
                  `settings-nav-link ${isActive ? 'active' : ''}`
                }
              >
                <svg className="settings-nav-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                </svg>
                Profile
              </NavLink>
            </li>
            <li className="settings-nav-item">
              <NavLink 
                to="/settings/security" 
                className={({ isActive }) => 
                  `settings-nav-link ${isActive ? 'active' : ''}`
                }
              >
                <svg className="settings-nav-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
                Security
              </NavLink>
            </li>
            <li className="settings-nav-item">
              <NavLink 
                to="/settings/notifications" 
                className={({ isActive }) => 
                  `settings-nav-link ${isActive ? 'active' : ''}`
                }
              >
                <svg className="settings-nav-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                </svg>
                Notifications
              </NavLink>
            </li>
          </ul>
        </nav>

        <div className="settings-content">
          <Outlet />
        </div>
      </div>
    </div>
  );
};

export default SettingsLayout;
