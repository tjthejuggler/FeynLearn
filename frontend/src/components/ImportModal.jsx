import React, { useState } from 'react';
import './ImportModal.css';

function ImportModal({ isOpen, onClose, onImportSuccess }) {
  const [jsonText, setJsonText] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleImport = async () => {
    setError('');
    setLoading(true);

    try {
      // Parse JSON
      const jsonData = JSON.parse(jsonText);

      // Send to API
      const response = await fetch('/api/import/session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ json_data: jsonData }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Import failed');
      }

      const result = await response.json();
      
      // Success!
      setJsonText('');
      onImportSuccess(result);
      onClose();
      
    } catch (err) {
      if (err instanceof SyntaxError) {
        setError('Invalid JSON format. Please check your JSON and try again.');
      } else {
        setError(err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handlePaste = async () => {
    try {
      const text = await navigator.clipboard.readText();
      setJsonText(text);
      setError('');
    } catch (err) {
      setError('Failed to read from clipboard. Please paste manually.');
    }
  };

  if (!isOpen) return null;

  return (
    <div className="import-modal-overlay" onClick={onClose}>
      <div className="import-modal" onClick={(e) => e.stopPropagation()}>
        <div className="import-modal-header">
          <h2>📥 Import Learning Session</h2>
          <button className="close-button" onClick={onClose}>×</button>
        </div>

        <div className="import-modal-body">
          <p className="import-instructions">
            Paste the JSON output from your LLM conversation below:
          </p>

          <div className="import-actions">
            <button 
              className="paste-button" 
              onClick={handlePaste}
              disabled={loading}
            >
              📋 Paste from Clipboard
            </button>
          </div>

          <textarea
            className="json-input"
            value={jsonText}
            onChange={(e) => {
              setJsonText(e.target.value);
              setError('');
            }}
            placeholder='Paste your JSON here...'
            disabled={loading}
          />

          {error && (
            <div className="import-error">
              ⚠️ {error}
            </div>
          )}

          <div className="import-modal-footer">
            <button 
              className="cancel-button" 
              onClick={onClose}
              disabled={loading}
            >
              Cancel
            </button>
            <button 
              className="import-button" 
              onClick={handleImport}
              disabled={loading || !jsonText.trim()}
            >
              {loading ? 'Importing...' : '✨ Import Session'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ImportModal;