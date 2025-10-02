import { useState, useEffect } from 'react';
import { getDeweyCategories } from '../services/api';
import { STATE_LABELS } from '../utils/colors';

function Filters({ filters, onFilterChange }) {
  const [deweyCategories, setDeweyCategories] = useState([]);
  const [localFilters, setLocalFilters] = useState(filters);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const categories = await getDeweyCategories();
        setDeweyCategories(categories);
      } catch (error) {
        console.error('Error fetching Dewey categories:', error);
      }
    };
    fetchCategories();
  }, []);

  useEffect(() => {
    setLocalFilters(filters);
  }, [filters]);

  const handleStateToggle = (state) => {
    const newStates = localFilters.states.includes(state)
      ? localFilters.states.filter(s => s !== state)
      : [...localFilters.states, state];
    
    setLocalFilters({ ...localFilters, states: newStates });
  };

  const handleDeweyChange = (e) => {
    setLocalFilters({ ...localFilters, deweyCode: e.target.value || null });
  };

  const handleStartDateChange = (e) => {
    setLocalFilters({ ...localFilters, startDate: e.target.value || null });
  };

  const handleEndDateChange = (e) => {
    setLocalFilters({ ...localFilters, endDate: e.target.value || null });
  };

  const handleConfidenceChange = (e) => {
    setLocalFilters({ ...localFilters, minConfidence: parseFloat(e.target.value) });
  };

  const handleErrorTypeChange = (e) => {
    setLocalFilters({ ...localFilters, errorType: e.target.value || null });
  };

  const handleApply = () => {
    onFilterChange(localFilters);
  };

  const handleReset = () => {
    const resetFilters = {
      deweyCode: null,
      states: [],
      startDate: null,
      endDate: null,
      minConfidence: 0,
      errorType: null
    };
    setLocalFilters(resetFilters);
    onFilterChange(resetFilters);
  };

  return (
    <div className="filters">
      <h3>Filters</h3>

      {/* Dewey Category Filter */}
      <div className="filter-group">
        <label htmlFor="dewey-filter">Dewey Category</label>
        <select
          id="dewey-filter"
          value={localFilters.deweyCode || ''}
          onChange={handleDeweyChange}
        >
          <option value="">All Categories</option>
          {deweyCategories.map(cat => (
            <option key={cat.code} value={cat.code}>
              {cat.code} - {cat.description}
            </option>
          ))}
        </select>
      </div>

      {/* Knowledge State Filter */}
      <div className="filter-group">
        <label>Knowledge State</label>
        <div className="checkbox-group">
          {Object.entries(STATE_LABELS).map(([state, label]) => (
            <label key={state} className="checkbox-label">
              <input
                type="checkbox"
                checked={localFilters.states.includes(state)}
                onChange={() => handleStateToggle(state)}
              />
              <span>{label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Date Range Filter */}
      <div className="filter-group">
        <label htmlFor="start-date">Start Date</label>
        <input
          id="start-date"
          type="date"
          value={localFilters.startDate || ''}
          onChange={handleStartDateChange}
        />
      </div>

      <div className="filter-group">
        <label htmlFor="end-date">End Date</label>
        <input
          id="end-date"
          type="date"
          value={localFilters.endDate || ''}
          onChange={handleEndDateChange}
        />
      </div>

      {/* Confidence Level Filter */}
      <div className="filter-group">
        <label htmlFor="confidence-filter">
          Min Confidence: {Math.round(localFilters.minConfidence * 100)}%
        </label>
        <input
          id="confidence-filter"
          type="range"
          min="0"
          max="1"
          step="0.1"
          value={localFilters.minConfidence}
          onChange={handleConfidenceChange}
        />
      </div>

      {/* Error Type Filter */}
      <div className="filter-group">
        <label htmlFor="error-type-filter">Error Type</label>
        <select
          id="error-type-filter"
          value={localFilters.errorType || ''}
          onChange={handleErrorTypeChange}
        >
          <option value="">All Types</option>
          <option value="factual">Factual</option>
          <option value="logical">Logical</option>
        </select>
      </div>

      {/* Action Buttons */}
      <div className="filter-actions">
        <button className="btn btn-primary" onClick={handleApply}>
          Apply Filters
        </button>
        <button className="btn btn-secondary" onClick={handleReset}>
          Reset
        </button>
      </div>
    </div>
  );
}

export default Filters;