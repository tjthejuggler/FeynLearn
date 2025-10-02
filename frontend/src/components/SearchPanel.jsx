import { useState, useEffect } from 'react';
import { searchClaims, getSearchStats, getSocraticPrompt, getResearchPrompt } from '../services/api';
import { copyWithNotification } from '../utils/clipboard';
import './SearchPanel.css';

function SearchPanel({ onClose }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedClaims, setSelectedClaims] = useState(new Set());

  useEffect(() => {
    // Debounce search
    if (query.length < 2) {
      setResults([]);
      setStats(null);
      return;
    }

    const timeoutId = setTimeout(() => {
      performSearch();
    }, 500);

    return () => clearTimeout(timeoutId);
  }, [query]);

  const performSearch = async () => {
    setLoading(true);
    try {
      const [searchData, statsData] = await Promise.all([
        searchClaims(query, 50),
        getSearchStats(query)
      ]);
      setResults(searchData.results || []);
      setStats(statsData);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const toggleClaimSelection = (claimId) => {
    const newSelected = new Set(selectedClaims);
    if (newSelected.has(claimId)) {
      newSelected.delete(claimId);
    } else {
      newSelected.add(claimId);
    }
    setSelectedClaims(newSelected);
  };

  const handleSocraticPrompt = async () => {
    if (selectedClaims.size === 0) {
      alert('Please select at least one false claim');
      return;
    }

    try {
      const claimIds = Array.from(selectedClaims);
      const data = await getSocraticPrompt(claimIds);
      await copyWithNotification(
        data.prompt,
        `✓ Socratic prompt copied for ${claimIds.length} claims!`
      );
    } catch (error) {
      console.error('Failed to generate Socratic prompt:', error);
      alert('Failed to generate prompt. Make sure you selected false claims.');
    }
  };

  const handleResearchPrompt = async (dewey) => {
    try {
      const data = await getResearchPrompt(dewey);
      await copyWithNotification(
        data.prompt,
        `✓ Research prompt copied for ${dewey}!`
      );
    } catch (error) {
      console.error('Failed to generate research prompt:', error);
      alert('Failed to generate research prompt.');
    }
  };

  const falseClaims = results.filter(r => !r.claim.is_true);
  const selectedFalseClaims = falseClaims.filter(r => selectedClaims.has(r.claim.claim_id));

  return (
    <div className="search-panel-overlay" onClick={onClose}>
      <div className="search-panel" onClick={(e) => e.stopPropagation()}>
        <div className="search-panel-header">
          <h2>🔍 Search Claims</h2>
          <button className="close-button" onClick={onClose}>✕</button>
        </div>

        <div className="search-input-container">
          <input
            type="text"
            className="search-input"
            placeholder="Search claims by text..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            autoFocus
          />
          {loading && <div className="search-spinner"></div>}
        </div>

        {stats && (
          <div className="search-stats">
            <div className="stat-card">
              <div className="stat-value">{stats.total_matches}</div>
              <div className="stat-label">Total Matches</div>
            </div>
            <div className="stat-card success">
              <div className="stat-value">{stats.true_claims}</div>
              <div className="stat-label">True Claims</div>
            </div>
            <div className="stat-card error">
              <div className="stat-value">{stats.false_claims}</div>
              <div className="stat-label">False Claims</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.accuracy_rate}%</div>
              <div className="stat-label">Accuracy</div>
            </div>
          </div>
        )}

        {stats && stats.top_domains && stats.top_domains.length > 0 && (
          <div className="top-domains">
            <h3>Top Domains</h3>
            <div className="domain-list">
              {stats.top_domains.map(domain => (
                <div key={domain.dewey} className="domain-item">
                  <span className="domain-code">{domain.dewey}</span>
                  <span className="domain-count">{domain.count} claims</span>
                  <button
                    className="domain-action"
                    onClick={() => handleResearchPrompt(domain.dewey)}
                    title="Generate research prompt for this domain"
                  >
                    🔬
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="search-results">
          {results.length === 0 && query.length >= 2 && !loading && (
            <div className="no-results">
              No claims found matching "{query}"
            </div>
          )}

          {results.length > 0 && (
            <>
              <div className="results-header">
                <h3>Results ({results.length})</h3>
                {falseClaims.length > 0 && (
                  <button
                    className="action-button"
                    onClick={handleSocraticPrompt}
                    disabled={selectedFalseClaims.length === 0}
                  >
                    Generate Socratic Prompt ({selectedFalseClaims.length} selected)
                  </button>
                )}
              </div>

              <div className="results-list">
                {results.map((result) => (
                  <div
                    key={result.claim.claim_id}
                    className={`result-item ${result.claim.is_true ? 'true' : 'false'} ${
                      selectedClaims.has(result.claim.claim_id) ? 'selected' : ''
                    }`}
                  >
                    {!result.claim.is_true && (
                      <input
                        type="checkbox"
                        className="claim-checkbox"
                        checked={selectedClaims.has(result.claim.claim_id)}
                        onChange={() => toggleClaimSelection(result.claim.claim_id)}
                      />
                    )}
                    <div className="result-content">
                      <div className="result-status">
                        {result.claim.is_true ? '✓ TRUE' : '✗ FALSE'}
                      </div>
                      <div className="result-text">{result.claim.text}</div>
                      <div className="result-meta">
                        <span className="result-session">{result.session.topic}</span>
                        <span className="result-dewey">{result.session.dewey_decimal}</span>
                        <span className="result-confidence">
                          {Math.round(result.claim.confidence * 100)}% confidence
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default SearchPanel;