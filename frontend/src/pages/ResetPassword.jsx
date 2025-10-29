import { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import './Auth.css';

const ResetPassword = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const { resetPassword } = useAuthStore();
  
  const [formData, setFormData] = useState({
    password: '',
    confirm_password: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showPasswords, setShowPasswords] = useState({
    password: false,
    confirm: false,
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setError('');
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

  const passwordStrength = validatePassword(formData.password);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Validate passwords match
    if (formData.password !== formData.confirm_password) {
      setError('Passwords do not match');
      setLoading(false);
      return;
    }

    // Validate password strength
    if (!passwordStrength.isValid) {
      setError('Password does not meet requirements');
      setLoading(false);
      return;
    }

    try {
      await resetPassword({
        token,
        password: formData.password,
        confirm_password: formData.confirm_password,
      });

      // Redirect to login with success message
      navigate('/login', { 
        state: { message: 'Password reset successful! Please login with your new password.' }
      });
    } catch (err) {
      setError(
        err.response?.data?.details || 
        err.response?.data?.error || 
        'Failed to reset password. The link may be expired.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>Reset Password</h1>
          <p>Create a new password for your account</p>
        </div>

        {error && (
          <div className="alert alert-error">
            <span className="alert-icon">✕</span>
            <div className="alert-content">
              <p>{typeof error === 'object' ? JSON.stringify(error) : error}</p>
            </div>
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="password">New Password</label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPasswords.password ? 'text' : 'password'}
                id="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="Enter new password"
                required
                style={{ paddingRight: '2.5rem' }}
              />
              <button
                type="button"
                onClick={() => togglePasswordVisibility('password')}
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
                {showPasswords.password ? '🙈' : '👁️'}
              </button>
            </div>
            
            {formData.password && (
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
            {formData.confirm_password && formData.password !== formData.confirm_password && (
              <p className="form-error">Passwords do not match</p>
            )}
          </div>

          <button 
            type="submit" 
            className="btn-primary" 
            style={{ width: '100%' }}
            disabled={loading || !passwordStrength.isValid}
          >
            {loading ? 'Resetting Password...' : 'Reset Password'}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            <Link to="/login">Back to Login</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default ResetPassword;
