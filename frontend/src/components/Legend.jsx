import { STATE_COLORS, STATE_LABELS } from '../utils/colors';

function Legend({ onStateClick, activeStates }) {
  return (
    <div className="legend">
      <h3>Legend</h3>
      
      <div className="legend-section">
        <h4>Knowledge States</h4>
        <div className="legend-items">
          {Object.entries(STATE_COLORS).map(([state, color]) => (
            <div
              key={state}
              className={`legend-item ${activeStates.includes(state) ? 'active' : ''}`}
              onClick={() => onStateClick(state)}
              role="button"
              tabIndex={0}
              onKeyPress={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  onStateClick(state);
                }
              }}
              aria-label={`Filter by ${STATE_LABELS[state]}`}
            >
              <div
                className="legend-color"
                style={{ backgroundColor: color }}
              ></div>
              <span className="legend-label">{STATE_LABELS[state]}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="legend-section">
        <h4>Node Size</h4>
        <div className="legend-description">
          <p>Node size represents the number of claims in each category.</p>
          <div className="size-examples">
            <div className="size-example">
              <svg width="30" height="30">
                <circle cx="15" cy="15" r="5" fill="#6b7280" />
              </svg>
              <span>Few claims</span>
            </div>
            <div className="size-example">
              <svg width="30" height="30">
                <circle cx="15" cy="15" r="10" fill="#6b7280" />
              </svg>
              <span>Many claims</span>
            </div>
            <div className="size-example">
              <svg width="30" height="30">
                <circle cx="15" cy="15" r="15" fill="#6b7280" />
              </svg>
              <span>Very many claims</span>
            </div>
          </div>
        </div>
      </div>

      <div className="legend-section">
        <h4>Interactions</h4>
        <div className="legend-description">
          <ul>
            <li><strong>Click</strong> a node to view details</li>
            <li><strong>Drag</strong> nodes to reposition</li>
            <li><strong>Scroll</strong> to zoom in/out</li>
            <li><strong>Click</strong> a state to filter</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Legend;