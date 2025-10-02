import { useState, useEffect } from 'react';
import { formatDate } from '../utils/formatters';

function Timeline({ data, position, onPositionChange }) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [groupBy, setGroupBy] = useState('day');

  useEffect(() => {
    if (position !== null && position !== currentIndex) {
      setCurrentIndex(position);
    }
  }, [position]);

  useEffect(() => {
    if (!isPlaying || !data || data.length === 0) return;

    const interval = setInterval(() => {
      setCurrentIndex(prev => {
        const next = prev + 1;
        if (next >= data.length) {
          setIsPlaying(false);
          return prev;
        }
        onPositionChange(next);
        return next;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [isPlaying, data, onPositionChange]);

  const handleSliderChange = (e) => {
    const index = parseInt(e.target.value);
    setCurrentIndex(index);
    onPositionChange(index);
  };

  const handlePlayPause = () => {
    setIsPlaying(!isPlaying);
  };

  const handleReset = () => {
    setCurrentIndex(0);
    setIsPlaying(false);
    onPositionChange(0);
  };

  const handleGroupByChange = (e) => {
    setGroupBy(e.target.value);
    // In a real implementation, this would trigger a new API call
    // For now, we'll just update the local state
  };

  if (!data || data.length === 0) {
    return (
      <div className="timeline">
        <p className="no-data">No timeline data available</p>
      </div>
    );
  }

  const currentData = data[currentIndex] || data[0];

  return (
    <div className="timeline">
      <div className="timeline-header">
        <h3>Timeline</h3>
        <div className="timeline-controls">
          <label htmlFor="group-by">Group by:</label>
          <select
            id="group-by"
            value={groupBy}
            onChange={handleGroupByChange}
            className="group-by-select"
          >
            <option value="day">Day</option>
            <option value="week">Week</option>
            <option value="month">Month</option>
          </select>
        </div>
      </div>

      <div className="timeline-info">
        <div className="timeline-date">
          <strong>Date:</strong> {formatDate(currentData.date || currentData.period)}
        </div>
        <div className="timeline-stats">
          <span>Sessions: {currentData.session_count || 0}</span>
          <span>Claims: {currentData.total_claims || 0}</span>
        </div>
      </div>

      <div className="timeline-slider">
        <input
          type="range"
          min="0"
          max={data.length - 1}
          value={currentIndex}
          onChange={handleSliderChange}
          className="slider"
          aria-label="Timeline position"
        />
        <div className="timeline-markers">
          <span>{formatDate(data[0].date || data[0].period)}</span>
          <span>{formatDate(data[data.length - 1].date || data[data.length - 1].period)}</span>
        </div>
      </div>

      <div className="timeline-buttons">
        <button
          className="btn btn-icon"
          onClick={handlePlayPause}
          aria-label={isPlaying ? 'Pause' : 'Play'}
        >
          {isPlaying ? '⏸' : '▶'}
        </button>
        <button
          className="btn btn-icon"
          onClick={handleReset}
          aria-label="Reset"
        >
          ⏮
        </button>
        <div className="timeline-progress">
          {currentIndex + 1} / {data.length}
        </div>
      </div>
    </div>
  );
}

export default Timeline;