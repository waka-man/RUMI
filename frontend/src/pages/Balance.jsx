import { useState, useEffect } from 'react';
import { useHouseholdStore } from '../store/householdStore';
import { settlementAPI } from '../services/api';
import CreateSettlementModal from '../components/CreateSettlementModal';
import './Balance.css';

function Balance() {
  const { households, fetchHouseholds } = useHouseholdStore();
  const [selectedHousehold, setSelectedHousehold] = useState('');
  const [balances, setBalances] = useState([]);
  const [settlements, setSettlements] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [dataLoaded, setDataLoaded] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [selectedBalance, setSelectedBalance] = useState(null);

  useEffect(() => {
    if (!dataLoaded) {
      loadHouseholds();
    }
  }, [dataLoaded]);

  useEffect(() => {
    if (selectedHousehold) {
      loadBalanceData();
    }
  }, [selectedHousehold]);

  const loadHouseholds = async () => {
    try {
      await fetchHouseholds();
      setDataLoaded(true);
    } catch (err) {
      setError('Failed to load households');
      setDataLoaded(true);
    }
  };

  const loadBalanceData = async () => {
    try {
      setLoading(true);
      setError('');
      
      // The balances endpoint returns both balances and settlements
      const response = await settlementAPI.calculateBalances(selectedHousehold);
      
      // Convert balances object to array
      const balancesData = response.data.balances || {};
      const balancesArray = Object.entries(balancesData).map(([userId, data]) => ({
        user_id: userId,
        user_name: data.name,
        amount: data.balance
      }));
      
      // Get settlements from the same response
      const settlementsData = response.data.settlements || [];
      
      setBalances(balancesArray);
      setSettlements(settlementsData);
      
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load balance data');
      setBalances([]);
      setSettlements([]);
    } finally {
      setLoading(false);
    }
  };

  const getBalanceClass = (amount) => {
    if (amount > 0) return 'positive';
    if (amount < 0) return 'negative';
    return 'neutral';
  };

  const handleCreateSettlement = (settlement) => {
    setSelectedBalance(settlement);
    setShowCreateModal(true);
  };

  return (
    <div className="balance-page">
      <h1 className="page-title">BALANCE & SETTLEMENTS</h1>

      {error && <div className="error-message">{error}</div>}

      <div className="card">
        <div className="form-group">
          <label htmlFor="household-select">SELECT HOUSEHOLD</label>
          <select
            id="household-select"
            value={selectedHousehold}
            onChange={(e) => setSelectedHousehold(e.target.value)}
          >
            <option value="">-- choose household --</option>
            {households.map(household => (
              <option key={household.id} value={household.id}>
                {household.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading && (
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Calculating balances...</p>
        </div>
      )}

      {!loading && selectedHousehold && (
        <>
          {/* Current Balances */}
          <div className="card">
            <h2 className="section-title">CURRENT BALANCES</h2>
            {!balances || balances.length === 0 ? (
              <p className="empty-state">No expenses recorded yet.</p>
            ) : (
              <div className="balances-list">
                {balances.map((balance, index) => (
                  <div key={index} className={`balance-item ${getBalanceClass(balance.amount)}`}>
                    <div className="balance-info">
                      <span className="user-name">{balance.user_name}</span>
                      {balance.amount > 0 && (
                        <span className="balance-description">is owed</span>
                      )}
                      {balance.amount < 0 && (
                        <span className="balance-description">owes</span>
                      )}
                      {balance.amount === 0 && (
                        <span className="balance-description">is settled</span>
                      )}
                    </div>
                    <div className="balance-amount">
                      R₣{Math.abs(parseFloat(balance.amount)).toFixed(2)}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Settlement Suggestions */}
          <div className="card">
            <h2 className="section-title">SETTLEMENT SUGGESTIONS</h2>
            {!settlements || settlements.length === 0 ? (
              <p className="empty-state">Everyone is settled up!</p>
            ) : (
              <div className="settlements-list">
                {settlements.map((settlement, index) => (
                  <div key={index} className="settlement-item">
                    <div className="settlement-flow">
                      <span className="from-user">{settlement.from_user_name || settlement.from_user}</span>
                      <span className="arrow"></span>
                      <span className="to-user">{settlement.to_user_name || settlement.to_user}</span>
                    </div>
                    <div className="settlement-amount">
                      {parseFloat(settlement.amount).toFixed(2)}
                    </div>
                    <button
                      className="btn-create-settlement"
                      onClick={() => handleCreateSettlement(settlement)}
                    >
                      Create Settlement
                    </button>
                  </div>
                ))}
              </div>
            )}
            {settlements.length > 0 && (
              <div className="settlement-note">
                <p>
                  These are suggested payments to settle all balances 
                  with the minimum number of transactions.
                </p>
              </div>
            )}
          </div>
        </>
      )}

      {!loading && !selectedHousehold && (
        <div className="empty-state">
          Please select a household to view balances and settlements.
        </div>
      )}

      {/* Create Settlement Modal */}
      {showCreateModal && selectedBalance && (
        <CreateSettlementModal
          balance={selectedBalance}
          onClose={() => {
            setShowCreateModal(false);
            setSelectedBalance(null);
            loadBalanceData(); // Reload data after creating settlement
          }}
        />
      )}
    </div>
  );
}

export default Balance;
