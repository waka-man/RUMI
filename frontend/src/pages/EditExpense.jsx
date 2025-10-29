import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useHouseholdStore } from '../store/householdStore';
import { useExpenseStore } from '../store/expenseStore';
import { expenseAPI } from '../services/api';
import './AddExpense.css';

function EditExpense() {
  const { id } = useParams();
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const { households, fetchHouseholds } = useHouseholdStore();
  const { updateExpense, fetchLineItems, lineItems } = useExpenseStore();
  
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [formData, setFormData] = useState({
    household_id: '',
    paid_by: user?.id || '',
    amount: '',
    expense_name: '',
    description: '',
    category: '',
    date: new Date().toISOString().split('T')[0],
    change_reason: '',
  });
  const [showAutocomplete, setShowAutocomplete] = useState(false);
  const [filteredItems, setFilteredItems] = useState([]);

  useEffect(() => {
    loadData();
  }, [id]);

  useEffect(() => {
    if (formData.household_id) {
      fetchLineItems(formData.household_id);
    }
  }, [formData.household_id]);

  useEffect(() => {
    if (formData.expense_name) {
      const filtered = lineItems.filter(item =>
        item.expense_name.toLowerCase().includes(formData.expense_name.toLowerCase())
      );
      setFilteredItems(filtered);
      setShowAutocomplete(filtered.length > 0 && formData.expense_name.length > 0);
    } else {
      setFilteredItems([]);
      setShowAutocomplete(false);
    }
  }, [formData.expense_name, lineItems]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError('');
      await fetchHouseholds();
      
      // Fetch the expense
      const response = await expenseAPI.get(id);
      const expense = response.data.expense;
      
      // Check if user is the payer
      if (expense.paid_by !== user?.id) {
        setError('You can only edit expenses you created');
        return;
      }
      
      setFormData({
        household_id: expense.household_id,
        paid_by: expense.paid_by,
        amount: expense.amount,
        expense_name: expense.expense_name,
        description: expense.description || '',
        category: expense.category || '',
        date: expense.date,
        change_reason: '',
      });
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load expense');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');

    try {
      await updateExpense(id, formData);
      navigate('/expenses');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update expense');
    } finally {
      setSubmitting(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleAutocompleteSelect = (item) => {
    setFormData(prev => ({
      ...prev,
      expense_name: item.expense_name,
      category: item.category || prev.category
    }));
    setShowAutocomplete(false);
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading expense...</p>
      </div>
    );
  }

  if (error && !formData.expense_name) {
    return (
      <div className="add-expense-page">
        <h1 className="page-title">EDIT EXPENSE</h1>
        <div className="error-message">{error}</div>
        <button onClick={() => navigate('/expenses')} className="btn">
          BACK TO EXPENSES
        </button>
      </div>
    );
  }

  return (
    <div className="add-expense-page">
      <h1 className="page-title">EDIT EXPENSE</h1>

      {error && <div className="error-message">{error}</div>}

      <div className="info-message">
        <strong>[NOTE]</strong> Editing this expense will reset all approvals. 
        All household members will need to re-approve the expense.
      </div>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="household">HOUSEHOLD</label>
          <select
            id="household"
            name="household_id"
            value={formData.household_id}
            onChange={handleInputChange}
            required
            disabled
          >
            <option value="">-- select household --</option>
            {households.map(household => (
              <option key={household.id} value={household.id}>
                {household.name}
              </option>
            ))}
          </select>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="amount">AMOUNT (R₣)</label>
            <input
              type="number"
              id="amount"
              name="amount"
              value={formData.amount}
              onChange={handleInputChange}
              step="0.01"
              min="0.01"
              required
              autoFocus
            />
          </div>

          <div className="form-group">
            <label htmlFor="date">DATE</label>
            <input
              type="date"
              id="date"
              name="date"
              value={formData.date}
              onChange={handleInputChange}
              required
            />
          </div>
        </div>

        <div className="form-group autocomplete-wrapper">
          <label htmlFor="expense_name">EXPENSE NAME</label>
          <input
            type="text"
            id="expense_name"
            name="expense_name"
            value={formData.expense_name}
            onChange={handleInputChange}
            maxLength="255"
            required
            autoComplete="off"
          />
          {showAutocomplete && (
            <div className="autocomplete-dropdown">
              {filteredItems.map((item, index) => (
                <div
                  key={index}
                  className="autocomplete-item"
                  onClick={() => handleAutocompleteSelect(item)}
                >
                  {item.expense_name}
                  {item.category && <span className="item-category"> • {item.category}</span>}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="category">CATEGORY</label>
          <select
            id="category"
            name="category"
            value={formData.category}
            onChange={handleInputChange}
          >
            <option value="">-- select category --</option>
            <option value="Food">Food</option>
            <option value="Utilities">Utilities</option>
            <option value="Rent">Rent</option>
            <option value="Transportation">Transportation</option>
            <option value="Entertainment">Entertainment</option>
            <option value="Other">Other</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="description">
            DESCRIPTION (OPTIONAL)
            <span className="char-count">
              {formData.description.length}/250
            </span>
          </label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleInputChange}
            maxLength="250"
            rows="4"
          />
        </div>

        <div className="form-group">
          <label htmlFor="change_reason">
            REASON FOR CHANGE (REQUIRED)
            <span className="char-count">
              {formData.change_reason.length}/250
            </span>
          </label>
          <textarea
            id="change_reason"
            name="change_reason"
            value={formData.change_reason}
            onChange={handleInputChange}
            maxLength="250"
            rows="3"
            required
            placeholder="Explain why you are making these changes..."
          />
        </div>

        <div className="form-actions">
          <button
            type="button"
            onClick={() => navigate('/expenses')}
            className="btn"
          >
            CANCEL
          </button>
          <button
            type="submit"
            className="btn btn-success"
            disabled={submitting}
          >
            {submitting ? 'UPDATING...' : 'UPDATE EXPENSE'}
          </button>
        </div>
      </form>
    </div>
  );
}

export default EditExpense;
