import { useState } from 'react';
import useSettlementStore from '../store/settlementStore';
import './Modal.css';

const ConfirmReceiptModal = ({ settlement, onClose }) => {
  const { confirmReceipt, loading } = useSettlementStore();
  const [notes, setNotes] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      await confirmReceipt(settlement.id, { notes });
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to confirm receipt');
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>CONFIRM RECEIPT</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <div className="settlement-summary">
            <div className="summary-row">
              <span className="label">AMOUNT:</span>
              <span className="value">R₣{parseFloat(settlement.amount).toFixed(2)}</span>
            </div>
            <div className="summary-row">
              <span className="label">FROM:</span>
              <span className="value">{settlement.from_user_name}</span>
            </div>
            {settlement.payment_method && (
              <div className="summary-row">
                <span className="label">PAYMENT METHOD:</span>
                <span className="value">
                  {settlement.payment_method.replace('_', ' ').toUpperCase()}
                </span>
              </div>
            )}
            {settlement.payment_reference && (
              <div className="summary-row">
                <span className="label">REFERENCE:</span>
                <span className="value">{settlement.payment_reference}</span>
              </div>
            )}
            {settlement.proof_url && (
              <div className="summary-row">
                <span className="label">PROOF:</span>
                <a
                  href={settlement.proof_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="value link"
                >
                  View Payment Proof
                </a>
              </div>
            )}
          </div>

          {error && (
            <div className="error-message">{error}</div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="notes">Confirmation Notes</label>
              <textarea
                id="notes"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows="3"
                placeholder="Optional: Add any notes about receiving this payment..."
                disabled={loading}
              />
            </div>

            <div className="confirmation-warning">
              <p>⚠️ By confirming, you acknowledge that you have received the payment of <strong>R₣{parseFloat(settlement.amount).toFixed(2)}</strong> from <strong>{settlement.from_user_name}</strong>.</p>
              <p>This action cannot be undone.</p>
            </div>

            <div className="modal-actions">
              <button
                type="button"
                onClick={onClose}
                className="btn-secondary"
                disabled={loading}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn-primary"
                disabled={loading}
              >
                {loading ? 'Confirming...' : 'Confirm Receipt'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default ConfirmReceiptModal;
