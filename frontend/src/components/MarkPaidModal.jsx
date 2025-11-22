import { useState } from 'react';
import useSettlementStore from '../store/settlementStore';
import './Modal.css';

const MarkPaidModal = ({ settlement, onClose }) => {
  const { markAsPaid, loading } = useSettlementStore();
  const [formData, setFormData] = useState({
    payment_method: '',
    payment_reference: '',
    proof_url: '',
    notes: '',
  });
  const [errors, setErrors] = useState({});

  const paymentMethods = [
    { value: 'cash', label: 'Cash' },
    { value: 'bank_transfer', label: 'Bank Transfer' },
    { value: 'mobile_money', label: 'Mobile Money' },
    { value: 'check', label: 'Check' },
    { value: 'other', label: 'Other' },
  ];

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    // Clear error for this field
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  const validate = () => {
    const newErrors = {};
    if (!formData.payment_method) {
      newErrors.payment_method = 'Payment method is required';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    try {
      await markAsPaid(settlement.id, formData);
      onClose();
    } catch (error) {
      setErrors({ submit: error.message || 'Failed to mark settlement as paid' });
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>MARK AS PAID</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <div className="settlement-summary">
            <div className="summary-row">
              <span className="label">AMOUNT:</span>
              <span className="value">R₣{parseFloat(settlement.amount).toFixed(2)}</span>
            </div>
            <div className="summary-row">
              <span className="label">TO:</span>
              <span className="value">{settlement.to_user_name}</span>
            </div>
          </div>

          {errors.submit && (
            <div className="error-message">{errors.submit}</div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="payment_method">
                Payment Method <span className="required">*</span>
              </label>
              <select
                id="payment_method"
                name="payment_method"
                value={formData.payment_method}
                onChange={handleChange}
                className={errors.payment_method ? 'error' : ''}
                disabled={loading}
              >
                <option value="">Select payment method</option>
                {paymentMethods.map((method) => (
                  <option key={method.value} value={method.value}>
                    {method.label}
                  </option>
                ))}
              </select>
              {errors.payment_method && (
                <span className="error-text">{errors.payment_method}</span>
              )}
            </div>

            <div className="form-group">
              <label htmlFor="payment_reference">Payment Reference</label>
              <input
                type="text"
                id="payment_reference"
                name="payment_reference"
                value={formData.payment_reference}
                onChange={handleChange}
                placeholder="Transaction ID, check number, etc."
                disabled={loading}
              />
              <small className="help-text">Optional: Add a reference number for tracking</small>
            </div>

            <div className="form-group">
              <label htmlFor="proof_url">Proof URL</label>
              <input
                type="url"
                id="proof_url"
                name="proof_url"
                value={formData.proof_url}
                onChange={handleChange}
                placeholder="https://..."
                disabled={loading}
              />
              <small className="help-text">Optional: Link to payment receipt or screenshot</small>
            </div>

            <div className="form-group">
              <label htmlFor="notes">Notes</label>
              <textarea
                id="notes"
                name="notes"
                value={formData.notes}
                onChange={handleChange}
                rows="3"
                placeholder="Add any additional information..."
                disabled={loading}
              />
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
                {loading ? 'Marking...' : 'Mark as Paid'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default MarkPaidModal;
