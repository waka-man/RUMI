import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useHouseholdStore } from '../store/householdStore';
import { useExpenseStore } from '../store/expenseStore';
import ExpenseFilters from '../components/ExpenseFilters';
import ExpensePagination from '../components/ExpensePagination';
import './Expenses.css';

function Expenses() {
  const user = useAuthStore((state) => state.user);
  const { households, fetchHouseholds } = useHouseholdStore();
  const { 
    expenses, 
    pagination,
    filters,
    searchQuery,
    sortBy,
    sortOrder,
    fetchExpenses, 
    setFilter,
    approveExpense, 
    deleteExpense, 
    approveDeletion, 
    cancelDeletion 
  } = useExpenseStore();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedHousehold, setSelectedHousehold] = useState('all');
  const [approving, setApproving] = useState({});
  const [deleting, setDeleting] = useState({});
  const [deletionApproving, setDeletionApproving] = useState({});
  const [deleteConfirm, setDeleteConfirm] = useState(null);
  const [deletionReason, setDeletionReason] = useState('');
  const [dataLoaded, setDataLoaded] = useState(false);

  // Initial load
  useEffect(() => {
    if (!dataLoaded) {
      loadInitialData();
    }
  }, [dataLoaded]);

  // Reload when household changes
  useEffect(() => {
    if (dataLoaded && selectedHousehold !== 'all') {
      loadExpenses();
    }
  }, [selectedHousehold]);

  // Reload when search, sort, or pagination changes
  useEffect(() => {
    if (dataLoaded) {
      loadExpenses();
    }
  }, [searchQuery, sortBy, sortOrder, pagination.page, pagination.perPage, filters]);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      setError('');
      await fetchHouseholds();
      setDataLoaded(true);
      
      // Load expenses for all households by default
      loadExpenses();
    } catch (err) {
      setError('Failed to load data');
      setDataLoaded(true);
    } finally {
      setLoading(false);
    }
  };

  const loadExpenses = async () => {
    try {
      setLoading(true);
      setError('');
      
      // Use the new Feature 2 enhanced fetch with all filters
      const householdId = selectedHousehold === 'all' ? null : selectedHousehold;
      await fetchExpenses(householdId);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load expenses');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (expenseId) => {
    try {
      setApproving({ ...approving, [expenseId]: true });
      setError('');
      await approveExpense(expenseId);
      await loadExpenses(); // Reload to get updated approval status
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to approve expense');
    } finally {
      setApproving({ ...approving, [expenseId]: false });
    }
  };

  const handleDelete = async (expenseId) => {
    // Validate deletion reason
    if (!deletionReason.trim()) {
      setError('Deletion reason is required');
      return;
    }
    if (deletionReason.length > 250) {
      setError('Deletion reason must be 250 characters or less');
      return;
    }

    try {
      setDeleting({ ...deleting, [expenseId]: true });
      setError('');
      await deleteExpense(expenseId, deletionReason);
      setDeleteConfirm(null);
      setDeletionReason('');
    } catch (err) {
      setError(err.response?.data?.message || err.response?.data?.error || 'Failed to request deletion');
    } finally {
      setDeleting({ ...deleting, [expenseId]: false });
    }
  };

  const handleApproveDeletion = async (expenseId) => {
    try {
      setDeletionApproving({ ...deletionApproving, [expenseId]: true });
      setError('');
      await approveDeletion(expenseId, 'approved');
      await loadExpenses(); // Reload to get updated deletion approval status
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to approve deletion');
    } finally {
      setDeletionApproving({ ...deletionApproving, [expenseId]: false });
    }
  };

  const handleRejectDeletion = async (expenseId) => {
    try {
      setDeletionApproving({ ...deletionApproving, [expenseId]: true });
      setError('');
      await approveDeletion(expenseId, 'rejected');
      await loadExpenses(); // Reload to get updated deletion approval status
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to reject deletion');
    } finally {
      setDeletionApproving({ ...deletionApproving, [expenseId]: false });
    }
  };

  const handleCancelDeletion = async (expenseId) => {
    try {
      setDeletionApproving({ ...deletionApproving, [expenseId]: true });
      setError('');
      await cancelDeletion(expenseId);
      await loadExpenses(); // Reload to get updated status
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to cancel deletion');
    } finally {
      setDeletionApproving({ ...deletionApproving, [expenseId]: false });
    }
  };

  // Filter expenses by status (Feature 2: status filter now in store)
  const filteredExpenses = expenses.filter(expense => {
    if (filters.status === 'pending') {
      return expense.status === 'pending';
    } else if (filters.status === 'approved') {
      return expense.status === 'approved';
    } else if (filters.status === 'my-pending') {
      return expense.approvals && !expense.approvals.some(approval => 
        approval.user_id === user?.id && approval.approved
      );
    }
    return true;
  });

  const hasUserApproved = (expense) => {
    return expense.approvals && expense.approvals.some(approval => 
      approval.user_id === user?.id && approval.approved
    );
  };

  const hasUserApprovedDeletion = (expense) => {
    return expense.deletion_approvals && expense.deletion_approvals.some(approval => 
      approval.user_id === user?.id && approval.approved
    );
  };

  const hasUserRejectedDeletion = (expense) => {
    return expense.deletion_approvals && expense.deletion_approvals.some(approval => 
      approval.user_id === user?.id && approval.status === 'rejected'
    );
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading expenses...</p>
      </div>
    );
  }

  return (
    <div className="expenses-page">
      <div className="page-header">
        <h1 className="page-title">EXPENSES</h1>
        <Link to="/expenses/add" className="btn btn-success">+ ADD EXPENSE</Link>
      </div>

      {error && <div className="error-message">{error}</div>}

      {/* Feature 2: Unified Filter Panel */}
      <ExpenseFilters 
        households={households}
        selectedHousehold={selectedHousehold}
        onHouseholdChange={setSelectedHousehold}
      />

      {/* Feature 2: Results count */}
      {pagination.total > 0 && (
        <div className="results-summary">
          Found {pagination.total} expense{pagination.total !== 1 ? 's' : ''}
        </div>
      )}

      {filteredExpenses.length === 0 ? (
        <div className="empty-state">
          {pagination.total === 0 ? (
            <>No expenses found. <Link to="/expenses/add">Add your first expense</Link></>
          ) : (
            'No expenses match your current filters.'
          )}
        </div>
      ) : (
        <div className="expenses-list">
          {filteredExpenses.map(expense => (
            <div key={expense.id} className="expense-card">
              <div className="expense-header">
                <div className="expense-main-info">
                  <h3 className="expense-name">{expense.expense_name}</h3>
                  {expense.description && (
                    <p className="expense-description">{expense.description}</p>
                  )}
                </div>
                <div className="expense-amount">
                  {parseFloat(expense.amount).toFixed(2)}
                </div>
              </div>

              <div className="expense-details">
                <div className="detail-item">
                  <span className="label">Paid by</span>
                  <span className="value">{expense.payer_name}</span>
                </div>
                <div className="detail-item">
                  <span className="label">Date</span>
                  <span className="value">
                    {new Date(expense.date).toLocaleDateString()}
                  </span>
                </div>
                <div className="detail-item">
                  <span className="label">Category</span>
                  <span className="value">{expense.category || 'uncategorized'}</span>
                </div>
                <div className="detail-item">
                  <span className="label">Household</span>
                  <span className="value">{expense.household_name}</span>
                </div>
              </div>

              <div className="expense-approvals">
                <div className="approval-header">
                  <span className="label">Approvals</span>
                  <span className={`status-badge ${expense.status}`}>
                    {expense.status === 'approved' ? 'APPROVED' : 
                     expense.status === 'pending_deletion' ? 'PENDING DELETION' : 
                     'PENDING'}
                  </span>
                </div>
                <div className="approval-list">
                  {expense.approvals && expense.approvals.map(approval => (
                    <label 
                      key={approval.user_id} 
                      className="approval-checkbox"
                    >
                      <input 
                        type="checkbox" 
                        checked={approval.approved} 
                        disabled 
                        readOnly
                      />
                      <span className="checkbox-label">{approval.user_name}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Display latest change reason if edited */}
              {expense.edit_history && expense.edit_history.length > 0 && (
                <div className="expense-change-reason">
                  <div className="change-reason-header">
                    <span className="label">LAST CHANGE REASON</span>
                    <span className="timestamp">
                      {new Date(expense.edit_history[0].edited_at).toLocaleString()} by {expense.edit_history[0].editor_name}
                    </span>
                  </div>
                  <p className="reason-text">{expense.edit_history[0].change_reason}</p>
                </div>
              )}

              {/* Display deletion reason if pending deletion */}
              {expense.status === 'pending_deletion' && expense.deletion_reason && (
                <div className="expense-deletion-reason">
                  <div className="deletion-reason-header">
                    <span className="label">DELETION REASON</span>
                  </div>
                  <p className="reason-text">{expense.deletion_reason}</p>
                </div>
              )}

              {/* Deletion Approval Section */}
              {expense.status === 'pending_deletion' && expense.deletion_approvals && (
                <div className="expense-approvals deletion-approvals">
                  <div className="approval-header">
                    <span className="label">Deletion Approvals</span>
                  </div>
                  <div className="approval-list">
                    {expense.deletion_approvals.map(approval => (
                      <label 
                        key={approval.user_id} 
                        className="approval-checkbox"
                      >
                        <input 
                          type="checkbox" 
                          checked={approval.approved} 
                          disabled 
                          readOnly
                        />
                        <span className="checkbox-label">{approval.user_name}</span>
                      </label>
                    ))}
                  </div>
                </div>
              )}

              {/* Deletion Approval Actions (for non-requester members) */}
              {expense.status === 'pending_deletion' && 
               expense.deletion_requested_by !== user?.id && 
               !hasUserApprovedDeletion(expense) && 
               !hasUserRejectedDeletion(expense) && (
                <div className="expense-actions">
                  <button
                    onClick={() => handleApproveDeletion(expense.id)}
                    className="btn btn-danger"
                    disabled={deletionApproving[expense.id]}
                  >
                    {deletionApproving[expense.id] ? 'APPROVING...' : 'APPROVE DELETION'}
                  </button>
                  <button
                    onClick={() => handleRejectDeletion(expense.id)}
                    className="btn"
                    disabled={deletionApproving[expense.id]}
                  >
                    {deletionApproving[expense.id] ? 'REJECTING...' : 'REJECT DELETION'}
                  </button>
                </div>
              )}

              {/* Cancel Deletion Action (for requester only) */}
              {expense.status === 'pending_deletion' && 
               expense.deletion_requested_by === user?.id && (
                <div className="expense-actions">
                  <button
                    onClick={() => handleCancelDeletion(expense.id)}
                    className="btn"
                    disabled={deletionApproving[expense.id]}
                  >
                    {deletionApproving[expense.id] ? 'CANCELLING...' : 'CANCEL DELETION REQUEST'}
                  </button>
                </div>
              )}

              {/* Regular Approval Actions */}
              {expense.status !== 'pending_deletion' && !hasUserApproved(expense) && (
                <div className="expense-actions">
                  <button
                    onClick={() => handleApprove(expense.id)}
                    className="btn btn-success"
                    disabled={approving[expense.id]}
                  >
                    {approving[expense.id] ? 'APPROVING...' : 'APPROVE'}
                  </button>
                </div>
              )}

              {/* Edit and Delete Actions (only for expense owner and not pending deletion) */}
              {expense.paid_by === user?.id && expense.status !== 'pending_deletion' && (
                <div className="expense-actions">
                  <Link 
                    to={`/expenses/edit/${expense.id}`}
                    className="btn"
                  >
                    EDIT
                  </Link>
                  {deleteConfirm === expense.id ? (
                    <div className="delete-confirmation">
                      <div className="form-group">
                        <label htmlFor="deletion_reason">
                          REASON FOR DELETION (REQUIRED)
                          <span className="char-count">
                            {deletionReason.length}/250
                          </span>
                        </label>
                        <textarea
                          id="deletion_reason"
                          value={deletionReason}
                          onChange={(e) => setDeletionReason(e.target.value)}
                          maxLength="250"
                          rows="3"
                          placeholder="Explain why this expense should be deleted..."
                          autoFocus
                        />
                      </div>
                      <div className="confirmation-actions">
                        <button
                          onClick={() => handleDelete(expense.id)}
                          className="btn btn-danger"
                          disabled={deleting[expense.id] || !deletionReason.trim()}
                        >
                          {deleting[expense.id] ? 'REQUESTING...' : 'CONFIRM DELETE REQUEST'}
                        </button>
                        <button
                          onClick={() => {
                            setDeleteConfirm(null);
                            setDeletionReason('');
                          }}
                          className="btn"
                        >
                          CANCEL
                        </button>
                      </div>
                    </div>
                  ) : (
                    <button
                      onClick={() => setDeleteConfirm(expense.id)}
                      className="btn btn-danger"
                    >
                      DELETE
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Feature 2: Pagination */}
      {filteredExpenses.length > 0 && (
        <ExpensePagination />
      )}
    </div>
  );
}

export default Expenses;
