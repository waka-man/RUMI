import { useState, useEffect } from 'react';
import { useAuthStore } from '../store/authStore';
import './Settings.css';

const NotificationSettings = () => {
  const { user, updateNotificationPreferences } = useAuthStore();
  const [preferences, setPreferences] = useState({
    expense_added: true,
    settlement_due: true,
    approval_needed: true,
    password_changed: true,
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (user?.notification_preferences) {
      setPreferences(user.notification_preferences);
    }
  }, [user]);

  const handleToggle = (key) => {
    setPreferences({
      ...preferences,
      [key]: !preferences[key],
    });
    setError('');
    setSuccess('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const response = await updateNotificationPreferences(preferences);
      setSuccess('Notification preferences updated successfully');
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to update notification preferences');
    } finally {
      setLoading(false);
    }
  };

  const notificationOptions = [
    {
      key: 'expense_added',
      title: 'Expense Added',
      description: 'Get notified when a new expense is added to your household',
    },
    {
      key: 'settlement_due',
      title: 'Settlement Due',
      description: 'Receive reminders when you have pending settlements',
    },
    {
      key: 'approval_needed',
      title: 'Approval Needed',
      description: 'Get notified when an expense or deletion requires your approval',
    },
    {
      key: 'password_changed',
      title: 'Password Changed',
      description: 'Security alert when your password is changed',
    },
  ];

  return (
    <div className="settings-section">
      <div className="settings-section-header">
        <h2>Notification Preferences</h2>
        <p>Choose what notifications you want to receive via email</p>
      </div>

      {success && (
        <div className="alert alert-success">
          <span className="alert-icon">✓</span>
          <div className="alert-content">
            <p>{success}</p>
          </div>
        </div>
      )}

      {error && (
        <div className="alert alert-error">
          <span className="alert-icon">✕</span>
          <div className="alert-content">
            <p>{error}</p>
          </div>
        </div>
      )}

      {!user?.email_verified && (
        <div className="alert alert-warning">
          <span className="alert-icon">⚠️</span>
          <div className="alert-content">
            <p><strong>Email not verified</strong></p>
            <p>You need to verify your email address to receive email notifications.</p>
          </div>
        </div>
      )}

      <form className="settings-form" onSubmit={handleSubmit}>
        <div style={{ marginBottom: '1.5rem' }}>
          {notificationOptions.map((option) => (
            <div key={option.key} className="toggle-group">
              <div className="toggle-info">
                <h3>{option.title}</h3>
                <p>{option.description}</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences[option.key]}
                  onChange={() => handleToggle(option.key)}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>
          ))}
        </div>

        <div className="btn-group">
          <button 
            type="submit" 
            className="btn btn-primary"
            disabled={loading}
          >
            {loading ? 'Saving...' : 'Save Preferences'}
          </button>
          <button 
            type="button" 
            className="btn btn-danger"
            onClick={() => {
              if (user?.notification_preferences) {
                setPreferences(user.notification_preferences);
              }
              setError('');
              setSuccess('');
            }}
            disabled={loading}
          >
            Reset
          </button>
        </div>
      </form>
    </div>
  );
};

export default NotificationSettings;
