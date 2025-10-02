import { useState } from 'react';
import { 
  getFeynmanPrompt, 
  getExplorationPrompt, 
  getExpansionPrompt, 
  getSocraticPrompt, 
  getResearchPrompt,
  getDeweyCategories 
} from '../services/api';
import { copyWithNotification } from '../utils/clipboard';
import './PromptPanel.css';

function PromptPanel({ falseClaims = [] }) {
  const [loading, setLoading] = useState(false);
  const [selectedDewey, setSelectedDewey] = useState('');
  const [deweyCategories, setDeweyCategories] = useState([]);
  const [showDeweySelect, setShowDeweySelect] = useState(false);
  const [promptPreview, setPromptPreview] = useState(null);

  // Load Dewey categories when needed
  const loadDeweyCategories = async () => {
    if (deweyCategories.length === 0) {
      try {
        const data = await getDeweyCategories();
        setDeweyCategories(data.categories || []);
      } catch (error) {
        console.error('Failed to load Dewey categories:', error);
      }
    }
  };

  const handleCopyPrompt = async (promptFn, successMessage) => {
    setLoading(true);
    try {
      const data = await promptFn();
      await copyWithNotification(data.prompt, successMessage);
      setPromptPreview({ text: data.prompt, type: data.type });
    } catch (error) {
      console.error('Failed to get prompt:', error);
      alert('Failed to generate prompt. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleFeynmanPrompt = () => {
    handleCopyPrompt(
      getFeynmanPrompt,
      '✓ Feynman prompt copied! Paste into your LLM.'
    );
  };

  const handleExplorationPrompt = async () => {
    if (showDeweySelect && selectedDewey) {
      handleCopyPrompt(
        () => getExplorationPrompt(selectedDewey),
        `✓ Exploration prompt copied for ${selectedDewey}!`
      );
    } else {
      handleCopyPrompt(
        () => getExplorationPrompt(),
        '✓ Exploration prompt copied!'
      );
    }
  };

  const handleExpansionPrompt = async () => {
    if (!selectedDewey) {
      alert('Please select a domain first');
      return;
    }
    handleCopyPrompt(
      () => getExpansionPrompt(selectedDewey),
      `✓ Expansion prompt copied for ${selectedDewey}!`
    );
  };

  const handleSocraticPrompt = async () => {
    if (falseClaims.length === 0) {
      alert('No false claims available. Mark some claims as false first.');
      return;
    }
    
    const claimIds = falseClaims.map(c => c.claim_id);
    handleCopyPrompt(
      () => getSocraticPrompt(claimIds),
      `✓ Socratic prompt copied for ${claimIds.length} claims!`
    );
  };

  const handleResearchPrompt = async () => {
    if (!selectedDewey) {
      alert('Please select a domain first');
      return;
    }
    handleCopyPrompt(
      () => getResearchPrompt(selectedDewey),
      `✓ Research prompt copied for ${selectedDewey}!`
    );
  };

  const toggleDeweySelect = async () => {
    if (!showDeweySelect) {
      await loadDeweyCategories();
    }
    setShowDeweySelect(!showDeweySelect);
  };

  return (
    <div className="prompt-panel">
      <h2>🎯 Learning Prompts</h2>
      <p className="prompt-panel-description">
        Generate ready-to-use prompts for your LLM learning sessions
      </p>

      <div className="prompt-buttons">
        <button 
          className="prompt-button primary"
          onClick={handleFeynmanPrompt}
          disabled={loading}
        >
          <span className="prompt-icon">📚</span>
          <div className="prompt-button-content">
            <div className="prompt-button-title">Start Feynman Session</div>
            <div className="prompt-button-desc">Begin a new learning session</div>
          </div>
        </button>

        <button 
          className="prompt-button"
          onClick={handleExplorationPrompt}
          disabled={loading}
        >
          <span className="prompt-icon">🔍</span>
          <div className="prompt-button-content">
            <div className="prompt-button-title">Explore New Topic</div>
            <div className="prompt-button-desc">Discover something completely new</div>
          </div>
        </button>

        <div className="prompt-button-group">
          <button 
            className="prompt-button"
            onClick={handleExpansionPrompt}
            disabled={loading || !selectedDewey}
          >
            <span className="prompt-icon">📈</span>
            <div className="prompt-button-content">
              <div className="prompt-button-title">Expand Knowledge</div>
              <div className="prompt-button-desc">Deepen understanding in a domain</div>
            </div>
          </button>
          
          {showDeweySelect && (
            <select 
              className="dewey-select"
              value={selectedDewey}
              onChange={(e) => setSelectedDewey(e.target.value)}
            >
              <option value="">Select domain...</option>
              {deweyCategories.map(cat => (
                <option key={cat.code} value={cat.code}>
                  {cat.code} - {cat.name}
                </option>
              ))}
            </select>
          )}
          
          <button 
            className="dewey-toggle"
            onClick={toggleDeweySelect}
            title={showDeweySelect ? "Hide domain selector" : "Show domain selector"}
          >
            {showDeweySelect ? '▼' : '▶'}
          </button>
        </div>

        <button 
          className="prompt-button"
          onClick={handleSocraticPrompt}
          disabled={loading || falseClaims.length === 0}
        >
          <span className="prompt-icon">❓</span>
          <div className="prompt-button-content">
            <div className="prompt-button-title">Socratic Questions</div>
            <div className="prompt-button-desc">
              Correct misconceptions ({falseClaims.length} available)
            </div>
          </div>
        </button>

        <button 
          className="prompt-button"
          onClick={handleResearchPrompt}
          disabled={loading || !selectedDewey}
        >
          <span className="prompt-icon">🔬</span>
          <div className="prompt-button-content">
            <div className="prompt-button-title">Research Gaps</div>
            <div className="prompt-button-desc">Fill knowledge gaps in a domain</div>
          </div>
        </button>
      </div>

      {promptPreview && (
        <div className="prompt-preview">
          <div className="prompt-preview-header">
            <h3>Preview ({promptPreview.type})</h3>
            <button 
              className="close-preview"
              onClick={() => setPromptPreview(null)}
            >
              ✕
            </button>
          </div>
          <pre className="prompt-preview-text">
            {promptPreview.text.substring(0, 500)}...
          </pre>
          <p className="prompt-preview-note">
            Full prompt copied to clipboard!
          </p>
        </div>
      )}

      {loading && (
        <div className="prompt-loading">
          <div className="spinner"></div>
          <span>Generating prompt...</span>
        </div>
      )}
    </div>
  );
}

export default PromptPanel;