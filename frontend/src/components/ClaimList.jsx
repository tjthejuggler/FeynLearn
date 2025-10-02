import { useState } from 'react';
import { formatConfidence, formatErrorType, truncateText } from '../utils/formatters';

function ClaimList({ claims }) {
  const [expandedClaim, setExpandedClaim] = useState(null);

  const toggleExpand = (claimId) => {
    setExpandedClaim(expandedClaim === claimId ? null : claimId);
  };

  // Ensure claims is an array
  const claimsArray = Array.isArray(claims) ? claims : [];

  if (claimsArray.length === 0) {
    return <p className="no-data">No claims found</p>;
  }

  return (
    <div className="claim-list">
      {claimsArray.map((claim) => {
        const isExpanded = expandedClaim === claim.claim_id;
        
        return (
          <div key={claim.claim_id} className="claim-item">
            <div className="claim-header" onClick={() => toggleExpand(claim.claim_id)}>
              <div className="claim-status">
                <span className={`status-indicator ${claim.is_true ? 'true' : 'false'}`}>
                  {claim.is_true ? '✓' : '✗'}
                </span>
                <span className="status-label">
                  {claim.is_true ? 'True' : 'False'}
                </span>
              </div>
              <button 
                className="expand-btn"
                aria-label={isExpanded ? 'Collapse' : 'Expand'}
              >
                {isExpanded ? '▼' : '▶'}
              </button>
            </div>

            <div className="claim-content">
              <p className="claim-text">
                {isExpanded ? claim.text : truncateText(claim.text, 150)}
              </p>

              {isExpanded && (
                <div className="claim-details">
                  <div className="claim-meta">
                    <div className="meta-item">
                      <span className="meta-label">Confidence:</span>
                      <span className="meta-value">{formatConfidence(claim.confidence)}</span>
                    </div>
                    
                    {!claim.is_true && claim.error_type && (
                      <div className="meta-item">
                        <span className="meta-label">Error Type:</span>
                        <span className="meta-value error">
                          {formatErrorType(claim.error_type)}
                        </span>
                      </div>
                    )}

                    {claim.dewey_code && (
                      <div className="meta-item">
                        <span className="meta-label">Category:</span>
                        <span className="meta-value">{claim.dewey_code}</span>
                      </div>
                    )}
                  </div>

                  {claim.explanation && (
                    <div className="claim-explanation">
                      <strong>Explanation:</strong>
                      <p>{claim.explanation}</p>
                    </div>
                  )}

                  {claim.correction && (
                    <div className="claim-correction">
                      <strong>Correction:</strong>
                      <p>{claim.correction}</p>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="claim-footer">
              <span className="confidence-bar-container">
                <span 
                  className="confidence-bar"
                  style={{ 
                    width: `${(claim.confidence || 0) * 100}%`,
                    backgroundColor: claim.is_true ? '#10b981' : '#ef4444'
                  }}
                ></span>
              </span>
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default ClaimList;