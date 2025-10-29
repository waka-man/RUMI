import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import './Auth.css';

const VerifyEmail = () => {
  const { token } = useParams();
  const { verifyEmail } = useAuthStore();
  const [status, setStatus] = useState('verifying'); // verifying, success, error
  const [error, setError] = useState('');

  useEffect(() => {
    const verify = async () => {
      try {
        await verifyEmail(token);
        setStatus('success');
      } catch (err) {
        setStatus('error');
        setError(
          err.response?.data?.error || 
          'Failed to verify email. The link may be expired or invalid.'
        );
      }
    };

    verify();
  }, [token, verifyEmail]);

  return (
    <div className="auth-container">
      <div className="auth-card">
        {status === 'verifying' && (
          <>
            <div className="auth-header">
              <h1>Verifying Email</h1>
              <p>Please wait while we verify your email address...</p>
            </div>
            <div className="loading-container">
              <div className="spinner"></div>
            </div>
          </>
        )}

        {status === 'success' && (
          <>
            <div className="auth-header">
              <h1>Email Verified! ✓</h1>
              <p>Your email has been successfully verified</p>
            </div>
            <div className="alert alert-success">
              <span className="alert-icon">✓</span>
              <div className="alert-content">
                <p>
                  Your email address has been verified successfully. 
                  You can now receive email notifications.
                </p>
              </div>
            </div>
            <div className="auth-footer">
              <p>
                <Link to="/dashboard">Go to Dashboard</Link>
              </p>
            </div>
          </>
        )}

        {status === 'error' && (
          <>
            <div className="auth-header">
              <h1>Verification Failed</h1>
              <p>We couldn't verify your email address</p>
            </div>
            <div className="alert alert-error">
              <span className="alert-icon">✕</span>
              <div className="alert-content">
                <p>{error}</p>
              </div>
            </div>
            <div className="auth-footer">
              <p>
                <Link to="/settings/profile">Go to Settings</Link> to request a new verification email
              </p>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default VerifyEmail;
