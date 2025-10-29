import { useState, useEffect } from 'react';
import { useAuthStore } from '../store/authStore';
import './Settings.css';

const ProfileSettings = () => {
  const { user, updateProfile, resendVerification } = useAuthStore();
  const [formData, setFormData] = useState({
    username: '',
    name: '',
    email: '',
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');
  const [verificationSent, setVerificationSent] = useState(false);

  useEffect(() => {
    if (user) {
      setFormData({
        username: user.username || '',
        name: user.name || '',
        email: user.email || '',
      });
    }
  }, [user]);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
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
      // Only send fields that have changed
      const updates = {};
      if (formData.username !== user.username) updates.username = formData.username;
      if (formData.name !== user.name) updates.name = formData.name;
      if (formData.email !== user.email) updates.email = formData.email;

      if (Object.keys(updates).length === 0) {
        setError('No changes to save');
        setLoading(false);
        return;
      }

      const response = await updateProfile(updates);
      setSuccess(response.message || 'Profile updated successfully');

      // If email changed, show verification message
      if (updates.email) {
        setSuccess('Profile updated! Please check your new email to verify it.');
      }
    } catch (err) {
      setError(err.response?.data?.details || err.response?.data?.error || 'Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  const handleResendVerification = async () => {
    setLoading(true);
    setError('');
    setVerificationSent(false);

    try {
      await resendVerification();
      setVerificationSent(true);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to resend verification email');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="settings-section">
      <div className="settings-section-header">
        <h2>Profile Information</h2>
        <p>Update your personal information and email address</p>
      </div>

      {!user?.email_verified && (
        <div className="alert alert-warning">
          <span className="alert-icon">⚠️</span>
          <div className="alert-content">
            <p><strong>Email not verified</strong></p>
            <p>
              Please verify your email address to receive important notifications.{' '}
              <button 
                onClick={handleResendVerification} 
                className="btn-link"
                disabled={loading}
              >
                Resend verification email
              </button>
            </p>
            {verificationSent && (
              <p style={{ color: 'green', marginTop: '0.5rem' }}>
                ✓ Verification email sent! Check your inbox.
              </p>
            )}
          </div>
        </div>
      )}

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
          <label htmlFor="name">Full Name</label>
          <input
            type="text"
            id="name"
            name="name"
            value={formData.name}
            onChange={handleChange}
            placeholder="Enter your full name"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="username">Username</label>
          <input
            type="text"
            id="username"
            name="username"
            value={formData.username}
            onChange={handleChange}
            placeholder="Choose a unique username"
            pattern="[a-zA-Z0-9_]{3,50}"
            title="Username must be 3-50 characters long and contain only letters, numbers, and underscores"
          />
          <p className="form-help">
            3-50 characters. Letters, numbers, and underscores only.
          </p>
        </div>

        <div className="form-group">
          <label htmlFor="email">
            Email Address
            {user?.email_verified && (
              <span className="badge badge-success" style={{ marginLeft: '0.5rem' }}>
                Verified
              </span>
            )}
          </label>
          <input
            type="email"
            id="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            placeholder="Enter your email"
            required
          />
          <p className="form-help">
            {formData.email !== user?.email 
              ? 'Changing your email will require re-verification' 
              : 'We\'ll use this email for important notifications'}
          </p>
        </div>

        <div className="form-group">
          <label>Account Created</label>
          <input
            type="text"
            value={user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
            disabled
          />
        </div>

        <div className="btn-group">
          <button 
            type="submit" 
            className="btn btn-primary"
            disabled={loading}
          >
            {loading ? 'Saving...' : 'Save Changes'}
          </button>
          <button 
            type="button" 
            className="btn btn-danger"
            onClick={() => {
              setFormData({
                username: user.username || '',
                name: user.name || '',
                email: user.email || '',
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

export default ProfileSettings;
