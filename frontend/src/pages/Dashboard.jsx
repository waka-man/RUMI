import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useHouseholdStore } from '../store/householdStore';
import { useExpenseStore } from '../store/expenseStore';
import useSettlementStore from '../store/settlementStore';
import { settlementAPI } from '../services/api';
import './Dashboard.css';

function Dashboard() {
  const user = useAuthStore((state) => state.user);
  const { households, fetchHouseholds } = useHouseholdStore();
  const { expenses, fetchExpenses } = useExpenseStore();
  const { fetchPendingSettlements, pendingSettlements } = useSettlementStore();
  const [balances, setBalances] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dataLoaded, setDataLoaded] = useState(false);

  useEffect(() => {
    if (!dataLoaded) {
      loadDashboardData();
    }
  }, [dataLoaded]);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      setError('');
      
      // Load households first
      const householdsData = await fetchHouseholds();
      
      // Only fetch expenses and balances if user has households
      if (householdsData && householdsData.length > 0) {
        // Fetch ALL expenses in one call (no household_id = all households)
        await fetchExpenses();
        
        // Load balances for all households
        const balancePromises = householdsData.map(household => 
          settlementAPI.calculateBalances(household.id)
        );
        const balanceResults = await Promise.all(balancePromises);
        
        // Convert balances object to array for each household and combine
        const allBalances = balanceResults.flatMap(result => {
          const balancesData = result.data.balances || {};
          return Object.entries(balancesData).map(([userId, data]) => ({
            user_id: userId,
            user_name: data.name,
            amount: parseFloat(data.balance)
          }));
        });
        
        setBalances(allBalances);

        // Fetch pending settlements for all households
        householdsData.forEach(household => {
          fetchPendingSettlements(household.id);
        });
      }
      
      setDataLoaded(true);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load dashboard data');
      setDataLoaded(true);
    } finally {
      setLoading(false);
    }
  };

  const recentExpenses = expenses
    .sort((a, b) => new Date(b.date) - new Date(a.date))
    .slice(0, 5);

  const pendingApprovals = expenses.filter(expense => 
    expense.approvals && !expense.approvals.some(approval => 
      approval.user_id === user?.id && approval.approved
    )
  );

  const userBalances = balances.filter(balance => 
    balance.user_name === user?.name
  );

  const totalOwed = userBalances.reduce((sum, balance) => {
    return balance.amount < 0 ? sum + Math.abs(balance.amount) : sum;
  }, 0);

  const totalOwedToYou = userBalances.reduce((sum, balance) => {
    return balance.amount > 0 ? sum + balance.amount : sum;
  }, 0);

  // Get user's pending settlements (where they need to take action)
  const userPendingSettlements = pendingSettlements.filter(settlement => 
    settlement.from_user === user?.id || settlement.to_user === user?.id
  );

  const settlementsRequiringAction = userPendingSettlements.filter(settlement => {
    if (settlement.status === 'pending' && settlement.from_user === user?.id) return true;
    if (settlement.status === 'confirmed' && settlement.to_user === user?.id) return true;
    return false;
  });

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  return (
    <div className="dashboard-page">
      <div className="welcome-header">
        <h1 className="page-title">DASHBOARD</h1>
        <p className="welcome-text">Welcome back, {user?.username}</p>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="dashboard-grid">
        {/* Balance Summary */}
        <div className="balance-summary">
          <h2>YOUR BALANCE</h2>
          <div className="balance-details">
            {totalOwed > 0 && (
              <div className="balance-item negative">
                <span className="label">You owe</span>
                <span className="amount">R₣{totalOwed.toFixed(2)}</span>
              </div>
            )}
            {totalOwedToYou > 0 && (
              <div className="balance-item positive">
                <span className="label">Owed to you</span>
                <span className="amount">R₣{totalOwedToYou.toFixed(2)}</span>
              </div>
            )}
            {totalOwed === 0 && totalOwedToYou === 0 && (
              <div className="balance-item neutral">
                <span className="label">Status</span>
                <span className="amount">R₣0.00</span>
              </div>
            )}
          </div>
          <Link to="/balance" className="btn btn-primary btn-block">VIEW BALANCE DETAILS</Link>
        </div>

        {/* Pending Approvals */}
        <div className="info-card">
          <h2>PENDING APPROVALS</h2>
          <div className="info-number">{pendingApprovals.length}</div>
          <div className="info-label">
            {pendingApprovals.length === 1 ? 'expense awaiting approval' : 'expenses awaiting approval'}
          </div>
          {pendingApprovals.length > 0 && (
            <div className="info-actions">
              <Link to="/expenses" className="btn btn-primary">REVIEW EXPENSES</Link>
            </div>
          )}
        </div>

        {/* Pending Settlements */}
        <div className="info-card">
          <h2>PENDING SETTLEMENTS</h2>
          <div className="info-number">{settlementsRequiringAction.length}</div>
          <div className="info-label">
            {settlementsRequiringAction.length === 1 ? 'settlement needs action' : 'settlements need action'}
          </div>
          {settlementsRequiringAction.length > 0 && (
            <div className="info-actions">
              <Link to="/settlements" className="btn btn-primary">VIEW SETTLEMENTS</Link>
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="info-card">
          <h2>QUICK ACTIONS</h2>
          <div className="info-actions">
            <Link to="/expenses/add" className="btn btn-success">+ ADD EXPENSE</Link>
            <Link to="/households" className="btn btn-primary">MANAGE HOUSEHOLDS</Link>
          </div>
        </div>

        {/* Recent Expenses */}
        <div className="recent-expenses">
          <h2>RECENT EXPENSES</h2>
          {recentExpenses.length === 0 ? (
            <p className="empty-state">No expenses yet. Add your first expense to get started!</p>
          ) : (
            <div className="expense-list">
              {recentExpenses.map(expense => (
                <div key={expense.id} className="expense-item">
                  <div className="expense-item-header">
                    <div className="expense-item-main">
                      <div className={`status-indicator ${expense.status}`}>
                        {expense.status === 'approved' ? '✓' : 
                         expense.status === 'pending_deletion' ? '⚠' : '○'}
                      </div>
                      <div className="expense-item-info">
                        <div className="expense-item-name">{expense.expense_name}</div>
                        <div className="expense-item-meta">
                          <span className="meta-item">
                            <span className="meta-label">PAID BY:</span> {expense.payer_name}
                          </span>
                          <span className="meta-divider">•</span>
                          <span className="meta-item">
                            <span className="meta-label">DATE:</span> {new Date(expense.date).toLocaleDateString()}
                          </span>
                          {expense.category && (
                            <>
                              <span className="meta-divider">•</span>
                              <span className="meta-item">
                                <span className="meta-label">CAT:</span> {expense.category}
                              </span>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                    <div className="expense-item-amount">
                      R₣{parseFloat(expense.amount).toFixed(2)}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
          <Link to="/expenses" className="btn btn-primary btn-block">VIEW ALL EXPENSES</Link>
        </div>

        {/* Households */}
        <div className="households-card">
          <h2>YOUR HOUSEHOLDS</h2>
          {households.length === 0 ? (
            <p className="empty-state">You're not in any households yet.</p>
          ) : (
            <div className="household-list">
              {households.map(household => (
                <div key={household.id} className="household-item">
                  <span className="household-item-name">{household.name}</span>
                  <span className="member-count">
                    {household.member_count} {household.member_count === 1 ? 'member' : 'members'}
                  </span>
                </div>
              ))}
            </div>
          )}
          <Link to="/households" className="btn btn-primary btn-block">MANAGE HOUSEHOLDS</Link>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
