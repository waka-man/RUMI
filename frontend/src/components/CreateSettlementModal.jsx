import { useState, useEffect } from 'react';
import useSettlementStore from '../store/settlementStore';
import useHouseholdStore from '../store/householdStore';
import './Modal.css';

const CreateSettlementModal = ({ balance, onClose }) => {
  const { createSettlement, loading } = useSettlementStore();
  const { selectedHousehold } = useHouseholdStore();
  const [formData, setFormData] = useState({
    from_user: balance?.from_user || '',
    to_user: balance?.to_user || '',
    amount: balance?.amount || '',
    period_start: '',
    period_end: '',
    notes: '',
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    // Set default period to current month
    const now = new Date();
    const firstDay = new Date(now.getFullYear(), now.getMonth(), 1);
    const lastDay = new Date(now.getFullYear(), now.getMonth() + 1, 0);
    
    setFormData((prev) => ({
      ...prev,
      period_start: firstDay.toISOString().split('T')[0],
      period_end: lastDay.toISOString().split('T')[0],
    }));
  }, []);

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
    
    if (!formData.amount || parseFloat(formData.amount) <= 0) {
      newErrors.amount = 'Amount must be greater than 0';
    }
    if (!formData.period_start) {
      newErrors.period_start = 'Start date is required';
    }
    if (!formData.period_end) {
      newErrors.period_end = 'End date is required';
    }
    if (formData.period_start && formData.period_end && 
        new Date(formData.period_start) > new Date(formData.period_end)) {
      newErrors.period_end = 'End date must be after start date';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    try {
      await createSettlement(selectedHousehold, formData);
      onClose();
    } catch (error) {
      setErrors({ submit: error.message || 'Failed to create settlement' });
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>CREATE SETTLEMENT</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          {errors.submit && (
            <div className="error-message">{errors.submit}</div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="amount">
                Amount <span className="required">*</span>
              </label>
              <div className="input-with-prefix">
                <span className="prefix">R₣</span>
                <input
                  type="number"
                  id="amount"
                  name="amount"
                  value={formData.amount}
                  onChange={handleChange}
                  step="0.01"
                  min="0.01"
                  className={errors.amount ? 'error' : ''}
                  disabled={loading}
                  required
                />
              </div>
              {errors.amount && (
                <span className="error-text">{errors.amount}</span>
              )}
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="period_start">
                  Period Start <span className="required">*</span>
                </label>
                <input
                  type="date"
                  id="period_start"
                  name="period_start"
                  value={formData.period_start}
                  onChange={handleChange}
                  className={errors.period_start ? 'error' : ''}
                  disabled={loading}
                  required
                />
                {errors.period_start && (
                  <span className="error-text">{errors.period_start}</span>
                )}
              </div>

              <div className="form-group">
                <label htmlFor="period_end">
                  Period End <span className="required">*</span>
                </label>
                <input
                  type="date"
                  id="period_end"
                  name="period_end"
                  value={formData.period_end}
                  onChange={handleChange}
                  className={errors.period_end ? 'error' : ''}
                  disabled={loading}
                  required
                />
                {errors.period_end && (
                  <span className="error-text">{errors.period_end}</span>
                )}
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="notes">Notes</label>
              <textarea
                id="notes"
                name="notes"
                value={formData.notes}
                onChange={handleChange}
                rows="3"
                placeholder="Add notes about this settlement period..."
                disabled={loading}
              />
            </div>

            <div className="settlement-preview">
              <h3>SETTLEMENT PREVIEW</h3>
              <div className="preview-row">
                <span className="label">FROM:</span>
                <span className="value">{balance?.from_user_name || 'N/A'}</span>
              </div>
              <div className="preview-row">
                <span className="label">TO:</span>
                <span className="value">{balance?.to_user_name || 'N/A'}</span>
              </div>
              <div className="preview-row">
                <span className="label">AMOUNT:</span>
                <span className="value amount">R₣{formData.amount || '0.00'}</span>
              </div>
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
                {loading ? 'Creating...' : 'Create Settlement'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default CreateSettlementModal;
