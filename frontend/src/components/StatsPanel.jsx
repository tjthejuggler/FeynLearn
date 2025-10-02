import { formatNumber, formatPercentage } from '../utils/formatters';
import { getStateColor, STATE_LABELS } from '../utils/colors';

function StatsPanel({ stats }) {
  if (!stats) {
    return (
      <div className="stats-panel">
        <h3>Statistics</h3>
        <p className="no-data">No statistics available</p>
      </div>
    );
  }

  const totalClaims = stats.total_claims || 0;
  const trueClaims = stats.true_claims || 0;
  const falseClaims = stats.false_claims || 0;
  const accuracy = totalClaims > 0 ? trueClaims / totalClaims : 0;

  return (
    <div className="stats-panel">
      <h3>Overall Statistics</h3>

      {/* Main Stats */}
      <div className="stats-section">
        <div className="stat-card">
          <div className="stat-icon">📚</div>
          <div className="stat-info">
            <span className="stat-label">Total Sessions</span>
            <span className="stat-value">{formatNumber(stats.total_sessions)}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">💬</div>
          <div className="stat-info">
            <span className="stat-label">Total Claims</span>
            <span className="stat-value">{formatNumber(totalClaims)}</span>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">❓</div>
          <div className="stat-info">
            <span className="stat-label">Unknown Facts</span>
            <span className="stat-value">{formatNumber(stats.total_unknown_facts)}</span>
          </div>
        </div>
      </div>

      {/* Claims Breakdown */}
      <div className="stats-section">
        <h4>Claims Breakdown</h4>
        <div className="breakdown-stats">
          <div className="breakdown-item true">
            <span className="breakdown-label">True Claims</span>
            <span className="breakdown-value">{formatNumber(trueClaims)}</span>
            <span className="breakdown-percent">{formatPercentage(accuracy)}</span>
          </div>
          <div className="breakdown-item false">
            <span className="breakdown-label">False Claims</span>
            <span className="breakdown-value">{formatNumber(falseClaims)}</span>
            <span className="breakdown-percent">
              {formatPercentage(totalClaims > 0 ? falseClaims / totalClaims : 0)}
            </span>
          </div>
        </div>

        {/* Accuracy Bar */}
        <div className="accuracy-bar-container">
          <div className="accuracy-label">Overall Accuracy</div>
          <div className="accuracy-bar-bg">
            <div 
              className="accuracy-bar-fill"
              style={{ width: `${accuracy * 100}%` }}
            ></div>
          </div>
          <div className="accuracy-value">{formatPercentage(accuracy)}</div>
        </div>
      </div>

      {/* Knowledge State Distribution */}
      {stats.state_distribution && (
        <div className="stats-section">
          <h4>Knowledge States</h4>
          <div className="state-distribution">
            {Object.entries(stats.state_distribution).map(([state, count]) => (
              <div key={state} className="state-item">
                <div className="state-info">
                  <div 
                    className="state-color"
                    style={{ backgroundColor: getStateColor(state) }}
                  ></div>
                  <span className="state-label">{STATE_LABELS[state] || state}</span>
                </div>
                <span className="state-count">{formatNumber(count)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Most Studied Areas */}
      {stats.top_categories && stats.top_categories.length > 0 && (
        <div className="stats-section">
          <h4>Most Studied Areas</h4>
          <div className="top-categories">
            {stats.top_categories.slice(0, 5).map((cat, index) => (
              <div key={cat.dewey_code} className="category-item">
                <span className="category-rank">#{index + 1}</span>
                <div className="category-info">
                  <span className="category-code">{cat.dewey_code}</span>
                  <span className="category-desc">{cat.description}</span>
                </div>
                <span className="category-count">{formatNumber(cat.claim_count)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      {stats.recent_activity && (
        <div className="stats-section">
          <h4>Recent Activity</h4>
          <div className="recent-activity">
            <div className="activity-item">
              <span className="activity-label">Last 7 days</span>
              <span className="activity-value">
                {formatNumber(stats.recent_activity.last_7_days || 0)} sessions
              </span>
            </div>
            <div className="activity-item">
              <span className="activity-label">Last 30 days</span>
              <span className="activity-value">
                {formatNumber(stats.recent_activity.last_30_days || 0)} sessions
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default StatsPanel;