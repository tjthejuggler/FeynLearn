import { useState, useEffect } from 'react';
import './App.css';
import KnowledgeCloud from './components/KnowledgeCloud';
import Filters from './components/Filters';
import Timeline from './components/Timeline';
import DetailPanel from './components/DetailPanel';
import Legend from './components/Legend';
import StatsPanel from './components/StatsPanel';
import PromptPanel from './components/PromptPanel';
import SearchPanel from './components/SearchPanel';
import ImportModal from './components/ImportModal';
import { getVisualizationTree, getVisualizationStats, getTimeline, getClaims } from './services/api';

function App() {
  // State management
  const [treeData, setTreeData] = useState(null);
  const [stats, setStats] = useState(null);
  const [timelineData, setTimelineData] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [filters, setFilters] = useState({
    deweyCode: null,
    states: [],
    startDate: null,
    endDate: null,
    minConfidence: 0,
    errorType: null
  });
  const [timelinePosition, setTimelinePosition] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showSearch, setShowSearch] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [falseClaims, setFalseClaims] = useState([]);

  // Fetch data function (can be called to refresh)
  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const [tree, statsData, timeline] = await Promise.all([
        getVisualizationTree(),
        getVisualizationStats(),
        getTimeline('day')
      ]);
      
      // Extract data from API responses
      setTreeData(tree?.data || tree);
      setStats(statsData?.data || statsData);
      setTimelineData(timeline?.data || timeline || []);
    } catch (err) {
      console.error('Error fetching data:', err);
      setError(err.message || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  // Fetch initial data
  useEffect(() => {

    fetchData();
  }, []);

  // Fetch false claims for prompt generation
  useEffect(() => {
    const fetchFalseClaims = async () => {
      try {
        const data = await getClaims({ is_true: false, limit: 100 });
        // Extract data array from API response
        const claims = data?.data || data?.claims || data || [];
        setFalseClaims(Array.isArray(claims) ? claims : []);
      } catch (err) {
        console.error('Error fetching false claims:', err);
        setFalseClaims([]);
      }
    };

    fetchFalseClaims();
  }, []);

  // Handle filter changes
  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  // Handle timeline change
  const handleTimelineChange = (position) => {
    setTimelinePosition(position);
  };

  // Handle node selection
  const handleNodeSelect = (node) => {
    setSelectedNode(node);
  };

  // Handle node deselection
  const handleCloseDetail = () => {
    setSelectedNode(null);
  };

  // Handle state filter from legend
  const handleStateFilter = (state) => {
    setFilters(prev => ({
      ...prev,
      states: prev.states.includes(state)
        ? prev.states.filter(s => s !== state)
        : [...prev.states, state]
    }));
  };

  // Handle import success
  const handleImportSuccess = (result) => {
    // Refresh data after successful import
    fetchData();
    
    // Show success notification (you could add a toast notification here)
    console.log('Session imported successfully:', result);
  };

  // Handle clear database
  const handleClearDatabase = async () => {
    if (!window.confirm('Are you sure you want to clear ALL data? This cannot be undone!')) {
      return;
    }
    
    try {
      const response = await fetch('/api/admin/clear', { method: 'POST' });
      if (response.ok) {
        alert('Database cleared successfully');
        window.location.reload();
      } else {
        const error = await response.json();
        alert(`Failed to clear database: ${error.detail || 'Unknown error'}`);
      }
    } catch (error) {
      console.error('Error clearing database:', error);
      alert('Error clearing database');
    }
  };

  // Handle backup database
  const handleBackupDatabase = async () => {
    try {
      const response = await fetch('/api/admin/backup');
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `feynlearn_backup_${new Date().toISOString().replace(/[:.]/g, '-')}.db`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
      } else {
        alert('Failed to create backup');
      }
    } catch (error) {
      console.error('Error creating backup:', error);
      alert('Error creating backup');
    }
  };

  if (loading) {
    return (
      <div className="app loading">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>Loading knowledge cloud...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="app error">
        <div className="error-message">
          <h2>Error Loading Data</h2>
          <p>{error}</p>
          <button onClick={() => window.location.reload()}>Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div>
            <h1>FeynLearn - Knowledge Visualization</h1>
            <p>Interactive knowledge cloud based on the Feynman Technique</p>
          </div>
          <div className="header-actions">
            <button
              className="import-button-header"
              onClick={() => setShowImportModal(true)}
              title="Import session from JSON"
            >
              📥 Import Session
            </button>
            <button
              className="search-button"
              onClick={() => setShowSearch(true)}
              title="Search claims"
            >
              🔍 Search
            </button>
            <button
              className="backup-button"
              onClick={handleBackupDatabase}
              title="Backup database to file"
            >
              💾 Backup
            </button>
            <button
              className="clear-button"
              onClick={handleClearDatabase}
              title="Clear all data from database"
            >
              🗑️ Clear DB
            </button>
          </div>
        </div>
      </header>

      <div className="app-layout">
        {/* Left Sidebar */}
        <aside className="sidebar left">
          <PromptPanel falseClaims={falseClaims} />
          <StatsPanel stats={stats} />
          <Filters
            filters={filters}
            onFilterChange={handleFilterChange}
          />
          <Legend
            onStateClick={handleStateFilter}
            activeStates={filters.states}
          />
        </aside>

        {/* Main Content */}
        <main className="main-content">
          <div className="visualization-container">
            <KnowledgeCloud
              data={treeData}
              filters={filters}
              timelinePosition={timelinePosition}
              onNodeSelect={handleNodeSelect}
              selectedNode={selectedNode}
            />
          </div>
          
          <div className="timeline-container">
            <Timeline
              data={timelineData}
              position={timelinePosition}
              onPositionChange={handleTimelineChange}
            />
          </div>
        </main>

        {/* Right Sidebar - Detail Panel */}
        {selectedNode && (
          <aside className="sidebar right">
            <DetailPanel
              node={selectedNode}
              onClose={handleCloseDetail}
            />
          </aside>
        )}
      </div>

      {/* Search Panel Modal */}
      {showSearch && (
        <SearchPanel onClose={() => setShowSearch(false)} />
      )}

      {/* Import Modal */}
      <ImportModal
        isOpen={showImportModal}
        onClose={() => setShowImportModal(false)}
        onImportSuccess={handleImportSuccess}
      />
    </div>
  );
}

export default App;