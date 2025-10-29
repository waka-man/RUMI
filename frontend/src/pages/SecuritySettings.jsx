import { useState } from 'react';
import { useAuthStore } from '../store/authStore';
import './Settings.css';

const SecuritySettings = () => {
  const { user, changePassword } = useAuthStore();
  const [formData, setFormData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');
  const [showPasswords, setShowPasswords] = useState({
    current: false,
    new: false,
    confirm: false,
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setError('');
    setSuccess('');
  };

  const togglePasswordVisibility = (field) => {
    setShowPasswords({
      ...showPasswords,
      [field]: !showPasswords[field],
    });
  };

  const validatePassword = (password) => {
    const minLength = password.length >= 8;
    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumber = /[0-9]/.test(password);

    return {
      minLength,
      hasUpperCase,
      hasLowerCase,
      hasNumber,
      isValid: minLength && hasUpperCase && hasLowerCase && hasNumber,
    };
  };

  const passwordStrength = validatePassword(formData.new_password);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    // Validate passwords match
    if (formData.new_password !== formData.confirm_password) {
      setError('New passwords do not match');
      setLoading(false);
      return;
    }

    // Validate password strength
    if (!passwordStrength.isValid && formData.new_password) {
      setError('Password does not meet requirements');
      setLoading(false);
      return;
    }

    try {
      const response = await changePassword({
        current_password: formData.current_password,
        new_password: formData.new_password,
        confirm_password: formData.confirm_password,
      });

      setSuccess(response.message || 'Password changed successfully');
      
      // Clear form
      setFormData({
        current_password: '',
        new_password: '',
        confirm_password: '',
      });
    } catch (err) {
      setError(err.response?.data?.details || err.response?.data?.error || 'Failed to change password');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="settings-section">
      <div className="settings-section-header">
        <h2>Security</h2>
        <p>Manage your password and account security</p>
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
            <p>{typeof error === 'object' ? JSON.stringify(error) : error}</p>
          </div>
        </div>
      )}

      <form className="settings-form" onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="current_password">Current Password</label>
          <div style={{ position: 'relative' }}>
            <input
              type={showPasswords.current ? 'text' : 'password'}
              id="current_password"
              name="current_password"
              value={formData.current_password}
              onChange={handleChange}
              placeholder="Enter current password"
              required
              style={{ paddingRight: '2.5rem' }}
            />
            <button
              type="button"
              onClick={() => togglePasswordVisibility('current')}
              style={{
                position: 'absolute',
                right: '0.5rem',
                top: '50%',
                transform: 'translateY(-50%)',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                padding: '0.25rem',
              }}
            >
              {showPasswords.current ? '🙈' : '👁️'}
            </button>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="new_password">New Password</label>
          <div style={{ position: 'relative' }}>
            <input
              type={showPasswords.new ? 'text' : 'password'}
              id="new_password"
              name="new_password"
              value={formData.new_password}
              onChange={handleChange}
              placeholder="Enter new password"
              required
              style={{ paddingRight: '2.5rem' }}
            />
            <button
              type="button"
              onClick={() => togglePasswordVisibility('new')}
              style={{
                position: 'absolute',
                right: '0.5rem',
                top: '50%',
                transform: 'translateY(-50%)',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                padding: '0.25rem',
              }}
            >
              {showPasswords.new ? '🙈' : '👁️'}
            </button>
          </div>
          
          {formData.new_password && (
            <div style={{ marginTop: '0.75rem', fontSize: '0.85rem' }}>
              <p style={{ marginBottom: '0.5rem', fontWeight: '500' }}>Password Requirements:</p>
              <ul style={{ margin: 0, paddingLeft: '1.5rem' }}>
                <li style={{ color: passwordStrength.minLength ? 'green' : 'inherit' }}>
                  {passwordStrength.minLength ? '✓' : '○'} At least 8 characters
                </li>
                <li style={{ color: passwordStrength.hasUpperCase ? 'green' : 'inherit' }}>
                  {passwordStrength.hasUpperCase ? '✓' : '○'} One uppercase letter
                </li>
                <li style={{ color: passwordStrength.hasLowerCase ? 'green' : 'inherit' }}>
                  {passwordStrength.hasLowerCase ? '✓' : '○'} One lowercase letter
                </li>
                <li style={{ color: passwordStrength.hasNumber ? 'green' : 'inherit' }}>
                  {passwordStrength.hasNumber ? '✓' : '○'} One number
                </li>
              </ul>
            </div>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="confirm_password">Confirm New Password</label>
          <div style={{ position: 'relative' }}>
            <input
              type={showPasswords.confirm ? 'text' : 'password'}
              id="confirm_password"
              name="confirm_password"
              value={formData.confirm_password}
              onChange={handleChange}
              placeholder="Confirm new password"
              required
              style={{ paddingRight: '2.5rem' }}
            />
            <button
              type="button"
              onClick={() => togglePasswordVisibility('confirm')}
              style={{
                position: 'absolute',
                right: '0.5rem',
                top: '50%',
                transform: 'translateY(-50%)',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                padding: '0.25rem',
              }}
            >
              {showPasswords.confirm ? '🙈' : '👁️'}
            </button>
          </div>
          {formData.confirm_password && formData.new_password !== formData.confirm_password && (
            <p className="form-error">Passwords do not match</p>
          )}
        </div>

        {user?.last_password_change && (
          <div className="alert alert-info">
            <span className="alert-icon">ℹ️</span>
            <div className="alert-content">
              <p>
                Last password change: {new Date(user.last_password_change).toLocaleDateString()}
              </p>
            </div>
          </div>
        )}

        <div className="btn-group">
          <button 
            type="submit" 
            className="btn btn-primary"
            disabled={loading || !passwordStrength.isValid}
          >
            {loading ? 'Changing Password...' : 'Change Password'}
          </button>
          <button 
            type="button" 
            className="btn btn-danger"
            onClick={() => {
              setFormData({
                current_password: '',
                new_password: '',
                confirm_password: '',
              });
              setError('');
              setSuccess('');
            }}
            disabled={loading}
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
};

export default SecuritySettings;
