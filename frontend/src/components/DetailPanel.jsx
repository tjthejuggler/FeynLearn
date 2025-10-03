import { useState, useEffect } from 'react';
import { getDeweyStats, getClaims, getSessions } from '../services/api';
import { getStateColor, STATE_LABELS } from '../utils/colors';
import { formatDeweyCode, formatPercentage, formatNumber } from '../utils/formatters';
import ClaimList from './ClaimList';

function DetailPanel({ node, onClose }) {
  const [stats, setStats] = useState(null);
  const [claims, setClaims] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [unknownFacts, setUnknownFacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    const fetchDetails = async () => {
      if (!node) return;

      try {
        setLoading(true);
        
        const [statsData, claimsData, sessionsData] = await Promise.all([
          getDeweyStats(node.dewey_code),
          getClaims({ dewey_code: node.dewey_code, limit: 20 }),
          getSessions({ dewey_code: node.dewey_code, limit: 10 })
        ]);

        // Extract data arrays from API responses
        setStats(statsData?.data || statsData);
        setClaims(claimsData?.data || claimsData || []);
        const sessionsList = sessionsData?.data || sessionsData || [];
        setSessions(sessionsList);
        
        // Collect all unknown facts from sessions
        const allUnknownFacts = [];
        for (const session of sessionsList) {
          if (session.unknown_facts && session.unknown_facts.length > 0) {
            allUnknownFacts.push(...session.unknown_facts.map(fact => ({
              ...fact,
              session_topic: session.subject_title || session.topic,
              session_id: session.session_id
            })));
          }
        }
        setUnknownFacts(allUnknownFacts);
      } catch (error) {
        console.error('Error fetching details:', error);
        // Set empty arrays on error to prevent crashes
        setClaims([]);
        setSessions([]);
        setUnknownFacts([]);
      } finally {
        setLoading(false);
      }
    };

    fetchDetails();
  }, [node]);

  if (!node) return null;

  return (
    <div className="detail-panel">
      <div className="detail-header">
        <h2>Details</h2>
        <button 
          className="close-btn" 
          onClick={onClose}
          aria-label="Close detail panel"
        >
          ✕
        </button>
      </div>

      <div className="detail-content">
        {/* Category Info */}
        <div className="category-info">
          <h3>{formatDeweyCode(node.dewey_code, node.description)}</h3>
          <div 
            className="state-badge"
            style={{ backgroundColor: getStateColor(node.knowledge_state) }}
          >
            {STATE_LABELS[node.knowledge_state] || node.knowledge_state}
          </div>
        </div>

        {/* Tabs */}
        <div className="detail-tabs">
          <button
            className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
          >
            Overview
          </button>
          <button
            className={`tab ${activeTab === 'claims' ? 'active' : ''}`}
            onClick={() => setActiveTab('claims')}
          >
            Claims ({claims.length})
          </button>
          <button
            className={`tab ${activeTab === 'sessions' ? 'active' : ''}`}
            onClick={() => setActiveTab('sessions')}
          >
            Sessions ({sessions.length})
          </button>
          <button
            className={`tab ${activeTab === 'unknown' ? 'active' : ''}`}
            onClick={() => setActiveTab('unknown')}
          >
            Unknown ({unknownFacts.length})
          </button>
        </div>

        {/* Tab Content */}
        {loading ? (
          <div className="loading-state">
            <div className="spinner-small"></div>
            <p>Loading details...</p>
          </div>
        ) : (
          <div className="tab-content">
            {activeTab === 'overview' && (
              <div className="overview-tab">
                <div className="stats-grid">
                  <div className="stat-item">
                    <span className="stat-label">Total Claims</span>
                    <span className="stat-value">{formatNumber(stats?.total_claims ?? node.total_claims)}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">True Claims</span>
                    <span className="stat-value true">{formatNumber(stats?.true_claims ?? node.true_claims)}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">False Claims</span>
                    <span className="stat-value false">{formatNumber(stats?.false_claims ?? node.false_claims)}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">Unknown Facts</span>
                    <span className="stat-value">{formatNumber(stats?.unknown_facts ?? node.unknown_facts)}</span>
                  </div>
                  {stats && (
                    <>
                      <div className="stat-item">
                        <span className="stat-label">Accuracy</span>
                        <span className="stat-value">
                          {formatPercentage(stats.accuracy)}
                        </span>
                      </div>
                      <div className="stat-item">
                        <span className="stat-label">Avg Confidence</span>
                        <span className="stat-value">
                          {formatPercentage(stats.avg_confidence)}
                        </span>
                      </div>
                    </>
                  )}
                </div>

                {stats && stats.error_breakdown && (
                  <div className="error-breakdown">
                    <h4>Error Breakdown</h4>
                    <div className="error-stats">
                      <div className="error-item">
                        <span>Factual Errors:</span>
                        <span>{stats.error_breakdown.factual || 0}</span>
                      </div>
                      <div className="error-item">
                        <span>Logical Errors:</span>
                        <span>{stats.error_breakdown.logical || 0}</span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'claims' && (
              <div className="claims-tab">
                <ClaimList claims={claims} />
              </div>
            )}

            {activeTab === 'sessions' && (
              <div className="sessions-tab">
                {sessions.length === 0 ? (
                  <p className="no-data">No sessions found</p>
                ) : (
                  <div className="sessions-list">
                    {sessions.map(session => (
                      <div key={session.id} className="session-item">
                        <div className="session-header">
                          <strong>{session.topic}</strong>
                          <span className="session-date">
                            {new Date(session.timestamp).toLocaleDateString()}
                          </span>
                        </div>
                        <div className="session-stats">
                          <span>Claims: {session.total_claims}</span>
                          <span>True: {session.true_claims}</span>
                          <span>False: {session.false_claims}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === 'unknown' && (
              <div className="unknown-facts-tab">
                {unknownFacts.length === 0 ? (
                  <p className="no-data">No unknown facts found</p>
                ) : (
                  <div className="unknown-facts-list">
                    {unknownFacts.map(fact => (
                      <div key={fact.fact_id} className="unknown-fact-item">
                        <div className="fact-icon">❓</div>
                        <div className="fact-content">
                          <p className="fact-description">{fact.description}</p>
                          <div className="fact-meta">
                            <span className="fact-category">{fact.category || 'gap'}</span>
                            {fact.session_topic && (
                              <span className="fact-session">from: {fact.session_topic}</span>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default DetailPanel;