import { useState, useEffect, useRef } from 'react';
import './SettingsPanel.css';
import {
  clearDatabase,
  backupDatabase,
  restoreDatabase,
  getHousekeepingPrompt,
  importHousekeepingLabels,
  getHousekeepingStatistics
} from '../services/api';

function SettingsPanel({ isOpen, onClose }) {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);
  const [messageType, setMessageType] = useState('info'); // 'success', 'error', 'info'
  const fileInputRef = useRef(null);
  const panelRef = useRef(null);
  const [housekeepingPrompt, setHousekeepingPrompt] = useState('');
  const [labelsJson, setLabelsJson] = useState('');
  const [housekeepingStats, setHousekeepingStats] = useState(null);

  // Close on ESC key
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose]);

  // Close on backdrop click
  const handleBackdropClick = (e) => {
    if (panelRef.current && !panelRef.current.contains(e.target)) {
      onClose();
    }
  };

  const showMessage = (text, type = 'info') => {
    setMessage(text);
    setMessageType(type);
    setTimeout(() => setMessage(null), 5000);
  };

  const handleBackup = async () => {
    try {
      setLoading(true);
      await backupDatabase();
      showMessage('Database backup downloaded successfully', 'success');
    } catch (error) {
      console.error('Backup error:', error);
      showMessage(`Failed to backup database: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRestore = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Validate file extension
    if (!file.name.endsWith('.db')) {
      showMessage('Please select a valid .db file', 'error');
      return;
    }

    if (!window.confirm(
      'Are you sure you want to restore from this backup? ' +
      'Your current database will be backed up automatically before restoration.'
    )) {
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      return;
    }

    try {
      setLoading(true);
      await restoreDatabase(file);
      showMessage('Database restored successfully! Reloading...', 'success');
      
      // Reload page after short delay
      setTimeout(() => {
        window.location.reload();
      }, 1500);
    } catch (error) {
      console.error('Restore error:', error);
      showMessage(`Failed to restore database: ${error.message}`, 'error');
    } finally {
      setLoading(false);
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleClear = async () => {
    if (!window.confirm(
      '⚠️ WARNING: This will permanently delete ALL data from the database!\n\n' +
      'This action cannot be undone. Are you absolutely sure?'
    )) {
      return;
    }

    // Double confirmation for destructive action
    if (!window.confirm(
      'This is your final warning. All sessions, claims, and data will be lost.\n\n' +
      'Click OK to proceed with clearing the database.'
    )) {
      return;
    }

    try {
      setLoading(true);
      await clearDatabase();
      showMessage('Database cleared successfully! Reloading...', 'success');
      
      // Reload page after short delay
      setTimeout(() => {
        window.location.reload();
      }, 1500);
    } catch (error) {
      console.error('Clear error:', error);
      showMessage(`Failed to clear database: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleGeneratePrompt = async () => {
    try {
      setLoading(true);
      const data = await getHousekeepingPrompt();
      setHousekeepingPrompt(data.prompt);
      showMessage(`Generated prompt for ${data.unlabeled_count} unlabeled codes`, 'success');
    } catch (error) {
      console.error('Generate prompt error:', error);
      showMessage(`Failed to generate prompt: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleCopyPrompt = () => {
    navigator.clipboard.writeText(housekeepingPrompt);
    showMessage('Prompt copied to clipboard!', 'success');
  };

  const handleImportLabels = async () => {
    try {
      setLoading(true);
      const labels = JSON.parse(labelsJson);
      const result = await importHousekeepingLabels(labels, true);
      showMessage(`Successfully imported ${result.imported_count} labels!`, 'success');
      setLabelsJson('');
      // Refresh stats
      const stats = await getHousekeepingStatistics();
      setHousekeepingStats(stats);
    } catch (error) {
      console.error('Import labels error:', error);
      showMessage(`Failed to import labels: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleLoadStats = async () => {
    try {
      const stats = await getHousekeepingStatistics();
      setHousekeepingStats(stats);
    } catch (error) {
      console.error('Load stats error:', error);
    }
  };

  // Load stats when panel opens
  useEffect(() => {
    if (isOpen) {
      handleLoadStats();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className="settings-backdrop" onClick={handleBackdropClick}>
      <div className="settings-panel" ref={panelRef}>
        <div className="settings-header">
          <h2>⚙️ Settings</h2>
          <button className="close-button" onClick={onClose} aria-label="Close settings">
            ✕
          </button>
        </div>

        <div className="settings-content">
          {/* Message Display */}
          {message && (
            <div className={`settings-message ${messageType}`}>
              {message}
            </div>
          )}

          {/* Backup Section */}
          <section className="settings-section">
            <h3>💾 Backup Database</h3>
            <p className="section-description">
              Download a backup of your database to a file. This creates a snapshot of all your data.
            </p>
            <button
              className="settings-button backup-button"
              onClick={handleBackup}
              disabled={loading}
            >
              {loading ? 'Creating Backup...' : 'Download Backup'}
            </button>
          </section>

          {/* Restore Section */}
          <section className="settings-section">
            <h3>📥 Restore Database</h3>
            <p className="section-description">
              Restore your database from a previously saved backup file. Your current database will be backed up automatically before restoration.
            </p>
            <input
              ref={fileInputRef}
              type="file"
              accept=".db"
              onChange={handleRestore}
              style={{ display: 'none' }}
              id="restore-file-input"
            />
            <button
              className="settings-button restore-button"
              onClick={() => fileInputRef.current?.click()}
              disabled={loading}
            >
              {loading ? 'Restoring...' : 'Choose Backup File'}
            </button>
          </section>

          {/* Clear Section */}
          <section className="settings-section danger-section">
            <h3>🗑️ Clear Database</h3>
            <p className="section-description warning">
              ⚠️ <strong>Danger Zone:</strong> This will permanently delete ALL data from the database. This action cannot be undone!
            </p>
            <button
              className="settings-button clear-button"
              onClick={handleClear}
              disabled={loading}
            >
              {loading ? 'Clearing...' : 'Clear All Data'}
            </button>
          </section>

          {/* Housekeeping Section */}
          <section className="settings-section">
            <h3>🏷️ Dewey Decimal Labels</h3>
            <p className="section-description">
              Generate labels for Dewey decimal codes in your knowledge graph to make tooltips more informative.
            </p>
            
            {housekeepingStats && (
              <div className="housekeeping-stats">
                <p><strong>Coverage:</strong> {housekeepingStats.labeled_codes} / {housekeepingStats.total_dewey_codes} codes labeled ({housekeepingStats.coverage_percentage}%)</p>
                {housekeepingStats.unlabeled_codes > 0 && (
                  <p className="warning">⚠️ {housekeepingStats.unlabeled_codes} codes need labels</p>
                )}
              </div>
            )}

            <div className="housekeeping-workflow">
              <div className="workflow-step">
                <h4>Step 1: Generate Prompt</h4>
                <button
                  className="settings-button"
                  onClick={handleGeneratePrompt}
                  disabled={loading}
                >
                  {loading ? 'Generating...' : 'Generate LLM Prompt'}
                </button>
                
                {housekeepingPrompt && (
                  <div className="prompt-display">
                    <textarea
                      value={housekeepingPrompt}
                      readOnly
                      rows="8"
                      className="prompt-textarea"
                    />
                    <button
                      className="settings-button"
                      onClick={handleCopyPrompt}
                    >
                      📋 Copy Prompt
                    </button>
                  </div>
                )}
              </div>

              <div className="workflow-step">
                <h4>Step 2: Get Labels from LLM</h4>
                <p className="step-description">
                  Copy the prompt above and send it to an LLM (ChatGPT, Claude, etc.).
                  It will respond with a JSON object mapping Dewey codes to labels.
                </p>
              </div>

              <div className="workflow-step">
                <h4>Step 3: Import Labels</h4>
                <textarea
                  value={labelsJson}
                  onChange={(e) => setLabelsJson(e.target.value)}
                  placeholder='Paste the JSON response here, e.g.: {"791.34": "Juggling and object manipulation"}'
                  rows="6"
                  className="labels-textarea"
                />
                <button
                  className="settings-button"
                  onClick={handleImportLabels}
                  disabled={loading || !labelsJson.trim()}
                >
                  {loading ? 'Importing...' : 'Import Labels'}
                </button>
              </div>
            </div>
          </section>
        </div>

        {/* Loading Overlay */}
        {loading && (
          <div className="settings-loading-overlay">
            <div className="spinner"></div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SettingsPanel;