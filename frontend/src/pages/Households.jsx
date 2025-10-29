import { useState, useEffect } from 'react';
import { useHouseholdStore } from '../store/householdStore';
import './Households.css';

function Households() {
  const { households, fetchHouseholds, createHousehold, joinHousehold, fetchMembers, leaveHousehold } = useHouseholdStore();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [showJoinForm, setShowJoinForm] = useState(false);
  const [selectedHousehold, setSelectedHousehold] = useState(null);
  const [householdMembers, setHouseholdMembers] = useState({});  // Store members per household
  const [newHouseholdName, setNewHouseholdName] = useState('');
  const [inviteCode, setInviteCode] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [dataLoaded, setDataLoaded] = useState(false);

  useEffect(() => {
    if (!dataLoaded) {
      loadHouseholds();
    }
  }, [dataLoaded]);

  useEffect(() => {
    if (selectedHousehold) {
      loadMembers(selectedHousehold);
    }
  }, [selectedHousehold]);

  const loadHouseholds = async () => {
    try {
      setLoading(true);
      setError('');
      await fetchHouseholds();
      setDataLoaded(true);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load households');
      setDataLoaded(true);
    } finally {
      setLoading(false);
    }
  };

  const loadMembers = async (householdId) => {
    try {
      // Don't reload if already loaded
      if (householdMembers[householdId]) {
        return;
      }
      
      const members = await fetchMembers(householdId);
      setHouseholdMembers(prev => ({
        ...prev,
        [householdId]: members || []
      }));
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load members');
    }
  };

  const handleCreateHousehold = async (e) => {
    e.preventDefault();
    
    if (!newHouseholdName.trim()) {
      setError('Please enter a household name');
      return;
    }

    try {
      setSubmitting(true);
      setError('');
      await createHousehold(newHouseholdName.trim());
      setSuccess('Household created successfully!');
      setNewHouseholdName('');
      setShowCreateForm(false);
      await loadHouseholds();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create household');
    } finally {
      setSubmitting(false);
    }
  };

  const handleJoinHousehold = async (e) => {
    e.preventDefault();
    
    if (!inviteCode.trim()) {
      setError('Please enter an invite code');
      return;
    }

    try {
      setSubmitting(true);
      setError('');
      await joinHousehold(inviteCode.trim());
      setSuccess('Successfully joined household!');
      setInviteCode('');
      setShowJoinForm(false);
      await loadHouseholds();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to join household');
    } finally {
      setSubmitting(false);
    }
  };

  const handleLeaveHousehold = async (householdId) => {
    if (!confirm('Are you sure you want to leave this household?')) {
      return;
    }

    try {
      setError('');
      await leaveHousehold(householdId);
      setSuccess('Successfully left household');
      if (selectedHousehold === householdId) {
        setSelectedHousehold(null);
      }
      await loadHouseholds();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to leave household');
    }
  };

  const copyInviteCode = (code) => {
    navigator.clipboard.writeText(code);
    setSuccess('Invite code copied to clipboard!');
    setTimeout(() => setSuccess(''), 2000);
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading households...</p>
      </div>
    );
  }

  return (
    <div className="households-page">
      <div className="page-header">
        <h1 className="page-title">HOUSEHOLDS</h1>
        <div className="header-actions">
          <button
            onClick={() => {
              setShowJoinForm(true);
              setShowCreateForm(false);
            }}
            className="btn btn-primary"
          >
            JOIN HOUSEHOLD
          </button>
          <button
            onClick={() => {
              setShowCreateForm(true);
              setShowJoinForm(false);
            }}
            className="btn btn-success"
          >
            + CREATE HOUSEHOLD
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      {showCreateForm && (
        <div className="form-card">
          <h3>CREATE NEW HOUSEHOLD</h3>
          <form onSubmit={handleCreateHousehold}>
            <div className="form-group">
              <label htmlFor="household-name">HOUSEHOLD NAME</label>
              <input
                type="text"
                id="household-name"
                value={newHouseholdName}
                onChange={(e) => setNewHouseholdName(e.target.value)}
                placeholder="my_apartment"
                maxLength="100"
                autoFocus
              />
            </div>
            <div className="form-actions">
              <button
                type="button"
                onClick={() => setShowCreateForm(false)}
                className="btn"
              >
                CANCEL
              </button>
              <button
                type="submit"
                className="btn btn-success"
                disabled={submitting}
              >
                {submitting ? 'CREATING...' : 'CREATE'}
              </button>
            </div>
          </form>
        </div>
      )}

      {showJoinForm && (
        <div className="form-card">
          <h3>JOIN HOUSEHOLD</h3>
          <form onSubmit={handleJoinHousehold}>
            <div className="form-group">
              <label htmlFor="invite-code">INVITE CODE</label>
              <input
                type="text"
                id="invite-code"
                value={inviteCode}
                onChange={(e) => setInviteCode(e.target.value)}
                placeholder="paste_code_here"
                autoFocus
              />
            </div>
            <div className="form-actions">
              <button
                type="button"
                onClick={() => setShowJoinForm(false)}
                className="btn"
              >
                CANCEL
              </button>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={submitting}
              >
                {submitting ? 'JOINING...' : 'JOIN'}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="households-grid">
        {households.length === 0 ? (
          <div className="empty-state">
            You're not in any households yet. Create one or join using an invite code!
          </div>
        ) : (
          <>
            {households.map(household => (
              <div
                key={household.id}
                className={`household-card ${selectedHousehold === household.id ? 'selected' : ''}`}
              >
                <div className="household-header">
                  <h3>{household.name.toUpperCase()}</h3>
                </div>

                <div className="household-invite">
                  <label>INVITE CODE</label>
                  <div className="invite-code-row">
                    <div className="invite-code">{household.invite_code}</div>
                    <button
                      onClick={() => copyInviteCode(household.invite_code)}
                      className="btn btn-sm"
                      title="Copy to clipboard"
                    >
                      COPY
                    </button>
                  </div>
                </div>

                {selectedHousehold === household.id && (
                  <div className="members-section">
                    <h4>MEMBERS ({household.member_count})</h4>
                    <div className="members-list">
                      {(householdMembers[household.id] || []).length === 0 ? (
                        <p className="empty-state">Loading members...</p>
                      ) : (
                        (householdMembers[household.id] || []).map(member => (
                          <div key={member.user_id} className="member-item">
                            <div className="member-info">
                              <span className="member-name">{member.name}</span>
                              <span className="member-email">{member.email}</span>
                            </div>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                )}

                <div className="household-actions">
                  <button
                    onClick={() => setSelectedHousehold(
                      selectedHousehold === household.id ? null : household.id
                    )}
                    className="btn btn-primary"
                  >
                    {selectedHousehold === household.id ? 'HIDE MEMBERS' : 'VIEW MEMBERS'}
                  </button>
                  <button
                    onClick={() => handleLeaveHousehold(household.id)}
                    className="btn btn-danger"
                  >
                    LEAVE
                  </button>
                </div>
              </div>
            ))}
          </>
        )}
      </div>
    </div>
  );
}

export default Households;
