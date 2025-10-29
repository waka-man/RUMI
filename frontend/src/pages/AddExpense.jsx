import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useHouseholdStore } from '../store/householdStore';
import { useExpenseStore } from '../store/expenseStore';
import './AddExpense.css';

function AddExpense() {
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const { households, members, fetchHouseholds, fetchMembers } = useHouseholdStore();
  const { lineItems, createExpense, fetchLineItems } = useExpenseStore();
  
  const [formData, setFormData] = useState({
    household_id: '',
    payer_id: '',
    amount: '',
    name: '',
    description: '',
    category: '',
    date: new Date().toISOString().split('T')[0],
  });
  
  const [showAutocomplete, setShowAutocomplete] = useState(false);
  const [filteredLineItems, setFilteredLineItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    if (formData.household_id) {
      fetchMembers(formData.household_id);
      fetchLineItems(formData.household_id);
      // Auto-select current user as payer
      if (!formData.payer_id) {
        setFormData(prev => ({ ...prev, payer_id: user?.id }));
      }
    }
  }, [formData.household_id]);

  useEffect(() => {
    // Filter line items based on name input
    if (formData.name && lineItems.length > 0) {
      const filtered = lineItems.filter(item =>
        item.expense_name.toLowerCase().includes(formData.name.toLowerCase())
      );
      setFilteredLineItems(filtered);
      setShowAutocomplete(filtered.length > 0 && formData.name !== '');
    } else {
      setFilteredLineItems([]);
      setShowAutocomplete(false);
    }
  }, [formData.name, lineItems]);

  const loadInitialData = async () => {
    try {
      await fetchHouseholds();
    } catch (err) {
      setError('Failed to load households');
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleNameChange = (e) => {
    setFormData(prev => ({ ...prev, name: e.target.value }));
  };

  const selectLineItem = (item) => {
    setFormData(prev => ({ 
      ...prev, 
      name: item.expense_name,
      category: item.category || prev.category
    }));
    setShowAutocomplete(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!formData.household_id) {
      setError('Please select a household');
      return;
    }
    if (!formData.payer_id) {
      setError('Please select who paid');
      return;
    }
    if (!formData.amount || parseFloat(formData.amount) <= 0) {
      setError('Please enter a valid amount');
      return;
    }
    if (!formData.name.trim()) {
      setError('Please enter an expense name');
      return;
    }
    if (formData.description && formData.description.length > 250) {
      setError('Description must be 250 characters or less');
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      const expenseData = {
        household_id: formData.household_id,
        paid_by: formData.payer_id,
        amount: parseFloat(formData.amount),
        expense_name: formData.name.trim(),
        description: formData.description.trim() || null,
        category: formData.category.trim() || null,
        date: formData.date,
      };
      
      await createExpense(expenseData);

      setSuccess('Expense created successfully!');
      
      // Reset form
      setTimeout(() => {
        navigate('/expenses');
      }, 1500);
      
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to create expense');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="add-expense-page">
      <h1 className="page-title">ADD EXPENSE</h1>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="household_id">HOUSEHOLD *</label>
            <select
              id="household_id"
              name="household_id"
              value={formData.household_id}
              onChange={handleChange}
              required
            >
              <option value="">-- select household --</option>
              {households.map(household => (
                <option key={household.id} value={household.id}>
                  {household.name}
                </option>
              ))}
            </select>
          </div>

          {formData.household_id && (
            <>
              <div className="form-group">
                <label htmlFor="payer_id">WHO PAID? *</label>
                <select
                  id="payer_id"
                  name="payer_id"
                  value={formData.payer_id}
                  onChange={handleChange}
                  required
                >
                  <option value="">-- select payer --</option>
                  {members.map(member => (
                    <option key={member.user_id} value={member.user_id}>
                      {member.name} {member.user_id === user?.id && '(you)'}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="amount">AMOUNT *</label>
                <input
                  type="number"
                  id="amount"
                  name="amount"
                  value={formData.amount}
                  onChange={handleChange}
                  step="0.01"
                  min="0.01"
                  placeholder="0.00"
                  required
                />
              </div>

              <div className="form-group autocomplete-wrapper">
                <label htmlFor="name">EXPENSE NAME *</label>
                <input
                  type="text"
                  id="name"
                  name="name"
                  value={formData.name}
                  onChange={handleNameChange}
                  placeholder="groceries"
                  maxLength="100"
                  required
                  autoComplete="off"
                />
                {showAutocomplete && (
                  <div className="autocomplete-dropdown">
                    {filteredLineItems.map((item, index) => (
                      <div
                        key={index}
                        className="autocomplete-item"
                        onClick={() => selectLineItem(item)}
                      >
                        {item.expense_name}
                        {item.category && <span className="item-category"> ({item.category})</span>}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="form-group">
                <label htmlFor="description">
                  DESCRIPTION (optional, max 250 chars)
                </label>
                <textarea
                  id="description"
                  name="description"
                  value={formData.description}
                  onChange={handleChange}
                  placeholder="additional details..."
                  maxLength="250"
                  rows="3"
                />
                <div className="char-count">
                  {formData.description.length}/250
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="category">CATEGORY (optional)</label>
                  <input
                    type="text"
                    id="category"
                    name="category"
                    value={formData.category}
                    onChange={handleChange}
                    placeholder="food"
                    maxLength="50"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="date">DATE *</label>
                  <input
                    type="date"
                    id="date"
                    name="date"
                    value={formData.date}
                    onChange={handleChange}
                    required
                  />
                </div>
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  onClick={() => navigate('/expenses')}
                  className="btn"
                  disabled={loading}
                >
                  CANCEL
                </button>
                <button
                  type="submit"
                  className="btn btn-success"
                  disabled={loading}
                >
                  {loading ? 'CREATING...' : 'CREATE EXPENSE'}
                </button>
              </div>
            </>
          )}
        </form>
      </div>
    </div>
  );
}

export default AddExpense;
