import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import useAuthStore from '../store/authStore';
import useHouseholdStore from '../store/householdStore';
import useSettlementStore from '../store/settlementStore';
import MarkPaidModal from '../components/MarkPaidModal';
import ConfirmReceiptModal from '../components/ConfirmReceiptModal';
import CommentsModal from '../components/CommentsModal';
import './Settlements.css';

const Settlements = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { selectedHousehold, households } = useHouseholdStore();
  const {
    settlements,
    loading,
    error,
    pagination,
    summary,
    fetchHistory,
    clearError,
  } = useSettlementStore();

  const [activeTab, setActiveTab] = useState('all'); // all, pending, completed
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedSettlement, setSelectedSettlement] = useState(null);
  const [showMarkPaidModal, setShowMarkPaidModal] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);
  const [showCommentsModal, setShowCommentsModal] = useState(false);

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }

    if (selectedHousehold) {
      loadSettlements();
    }
  }, [selectedHousehold, user, navigate, activeTab]);

  const loadSettlements = () => {
    if (!selectedHousehold) return;

    const filters = {};
    if (activeTab === 'pending') {
      filters.status = 'pending';
    } else if (activeTab === 'completed') {
      filters.status = 'completed';
    } else if (statusFilter) {
      filters.status = statusFilter;
    }

    fetchHistory(selectedHousehold, filters);
  };

  const getSettlementStatusBadge = (status) => {
    const statusConfig = {
      pending: { label: 'PENDING', className: 'status-pending' },
      confirmed: { label: 'CONFIRMED', className: 'status-confirmed' },
      completed: { label: 'COMPLETED', className: 'status-completed' },
      cancelled: { label: 'CANCELLED', className: 'status-cancelled' },
    };

    const config = statusConfig[status] || { label: status.toUpperCase(), className: '' };
    return <span className={`status-badge ${config.className}`}>{config.label}</span>;
  };

  const getUserRole = (settlement) => {
    if (settlement.from_user === user.id) return 'payer';
    if (settlement.to_user === user.id) return 'receiver';
    return 'observer';
  };

  const getActionNeeded = (settlement) => {
    const role = getUserRole(settlement);
    
    if (settlement.status === 'pending' && role === 'payer') {
      return 'Mark as Paid';
    }
    if (settlement.status === 'confirmed' && role === 'receiver') {
      return 'Confirm Receipt';
    }
    return null;
  };

  const handleMarkPaid = (settlement) => {
    setSelectedSettlement(settlement);
    setShowMarkPaidModal(true);
  };

  const handleConfirmReceipt = (settlement) => {
    setSelectedSettlement(settlement);
    setShowConfirmModal(true);
  };

  const handleComments = (settlement) => {
    setSelectedSettlement(settlement);
    setShowCommentsModal(true);
  };

  const handleCancelSettlement = async (settlement) => {
    if (!window.confirm('Are you sure you want to cancel this settlement?')) return;
    
    const reason = window.prompt('Please provide a reason for cancellation:');
    if (!reason) return;

    try {
      await useSettlementStore.getState().cancelSettlement(settlement.id, { reason });
    } catch (err) {
      console.error('Failed to cancel settlement:', err);
    }
  };

  if (!selectedHousehold) {
    return (
      <div className="settlements-page">
        <div className="page-header">
          <h1 className="page-title">SETTLEMENTS</h1>
        </div>
        <div className="no-household">
          <p>Please select a household to view settlements.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="settlements-page">
      <div className="page-header">
        <h1 className="page-title">SETTLEMENTS</h1>
        <div className="household-selector">
          <select
            value={selectedHousehold}
            onChange={(e) => useHouseholdStore.getState().setSelectedHousehold(e.target.value)}
            className="household-select"
          >
            {households.map((household) => (
              <option key={household.id} value={household.id}>
                {household.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="summary-cards">
        <div className="summary-card">
          <div className="summary-label">PENDING</div>
          <div className="summary-value">{summary.pendingCount}</div>
        </div>
        <div className="summary-card">
          <div className="summary-label">COMPLETED</div>
          <div className="summary-value">{summary.completedCount}</div>
        </div>
        <div className="summary-card">
          <div className="summary-label">TOTAL SETTLED</div>
          <div className="summary-value">R₣{summary.totalSettled.toFixed(2)}</div>
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <button
          className={`tab ${activeTab === 'all' ? 'active' : ''}`}
          onClick={() => setActiveTab('all')}
        >
          ALL
        </button>
        <button
          className={`tab ${activeTab === 'pending' ? 'active' : ''}`}
          onClick={() => setActiveTab('pending')}
        >
          PENDING
        </button>
        <button
          className={`tab ${activeTab === 'completed' ? 'active' : ''}`}
          onClick={() => setActiveTab('completed')}
        >
          COMPLETED
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="error-message">
          <p>{error}</p>
          <button onClick={clearError} className="btn-close">×</button>
        </div>
      )}

      {/* Settlements List */}
      {loading ? (
        <div className="loading">Loading settlements...</div>
      ) : settlements.length === 0 ? (
        <div className="no-settlements">
          <p>No settlements found.</p>
          <p className="hint">Settlements help track who owes what to whom.</p>
        </div>
      ) : (
        <div className="settlements-list">
          {settlements.map((settlement) => {
            const role = getUserRole(settlement);
            const actionNeeded = getActionNeeded(settlement);
            
            return (
              <div key={settlement.id} className="settlement-card">
                <div className="settlement-header">
                  <div className="settlement-parties">
                    <div className="party">
                      <span className="label">FROM:</span>
                      <span className={`name ${role === 'payer' ? 'you' : ''}`}>
                        {settlement.from_user === user.id ? 'YOU' : settlement.from_user_name}
                      </span>
                    </div>
                    <div className="arrow">→</div>
                    <div className="party">
                      <span className="label">TO:</span>
                      <span className={`name ${role === 'receiver' ? 'you' : ''}`}>
                        {settlement.to_user === user.id ? 'YOU' : settlement.to_user_name}
                      </span>
                    </div>
                  </div>
                  <div className="settlement-amount">
                    <span className="currency">R₣</span>
                    {parseFloat(settlement.amount).toFixed(2)}
                  </div>
                </div>

                <div className="settlement-details">
                  <div className="detail-row">
                    <span className="detail-label">STATUS:</span>
                    {getSettlementStatusBadge(settlement.status)}
                  </div>
                  <div className="detail-row">
                    <span className="detail-label">PERIOD:</span>
                    <span className="detail-value">
                      {new Date(settlement.period_start).toLocaleDateString()} - {new Date(settlement.period_end).toLocaleDateString()}
                    </span>
                  </div>
                  {settlement.payment_method && (
                    <div className="detail-row">
                      <span className="detail-label">PAYMENT METHOD:</span>
                      <span className="detail-value">{settlement.payment_method.replace('_', ' ').toUpperCase()}</span>
                    </div>
                  )}
                  {settlement.payment_reference && (
                    <div className="detail-row">
                      <span className="detail-label">REFERENCE:</span>
                      <span className="detail-value">{settlement.payment_reference}</span>
                    </div>
                  )}
                  {settlement.notes && (
                    <div className="detail-row">
                      <span className="detail-label">NOTES:</span>
                      <span className="detail-value">{settlement.notes}</span>
                    </div>
                  )}
                </div>

                {actionNeeded && (
                  <div className="action-needed">
                    <span className="action-label">ACTION NEEDED:</span>
                    <span className="action-text">{actionNeeded}</span>
                  </div>
                )}

                <div className="settlement-actions">
                  <button 
                    className="btn-secondary btn-small"
                    onClick={() => handleComments(settlement)}
                  >
                    Comments
                  </button>
                  {settlement.status === 'pending' && role === 'payer' && (
                    <button 
                      className="btn-primary btn-small"
                      onClick={() => handleMarkPaid(settlement)}
                    >
                      Mark as Paid
                    </button>
                  )}
                  {settlement.status === 'confirmed' && role === 'receiver' && (
                    <button 
                      className="btn-primary btn-small"
                      onClick={() => handleConfirmReceipt(settlement)}
                    >
                      Confirm Receipt
                    </button>
                  )}
                  {settlement.status === 'pending' && (
                    <button 
                      className="btn-danger btn-small"
                      onClick={() => handleCancelSettlement(settlement)}
                    >
                      Cancel
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Pagination */}
      {pagination.pages > 1 && (
        <div className="pagination">
          <button
            disabled={!pagination.hasPrev}
            onClick={() => fetchHistory(selectedHousehold, { page: pagination.page - 1 })}
            className="btn-secondary btn-small"
          >
            Previous
          </button>
          <span className="page-info">
            Page {pagination.page} of {pagination.pages}
          </span>
          <button
            disabled={!pagination.hasNext}
            onClick={() => fetchHistory(selectedHousehold, { page: pagination.page + 1 })}
            className="btn-secondary btn-small"
          >
            Next
          </button>
        </div>
      )}

      {/* Modals */}
      {showMarkPaidModal && selectedSettlement && (
        <MarkPaidModal
          settlement={selectedSettlement}
          onClose={() => {
            setShowMarkPaidModal(false);
            setSelectedSettlement(null);
          }}
        />
      )}

      {showConfirmModal && selectedSettlement && (
        <ConfirmReceiptModal
          settlement={selectedSettlement}
          onClose={() => {
            setShowConfirmModal(false);
            setSelectedSettlement(null);
          }}
        />
      )}

      {showCommentsModal && selectedSettlement && (
        <CommentsModal
          settlement={selectedSettlement}
          onClose={() => {
            setShowCommentsModal(false);
            setSelectedSettlement(null);
          }}
        />
      )}
    </div>
  );
};

export default Settlements;
