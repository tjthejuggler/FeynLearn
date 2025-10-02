export const STATE_COLORS = {
  mastered: '#10b981',      // Green
  learning: '#fbbf24',      // Yellow
  confused: '#f97316',      // Orange
  unknown: '#3b82f6',       // Blue
  regressed: '#ef4444',     // Red
  overconfident: '#a855f7'  // Purple
};

export function getStateColor(state) {
  return STATE_COLORS[state] || '#6b7280';
}

export const STATE_LABELS = {
  mastered: 'Mastered',
  learning: 'Learning',
  confused: 'Confused',
  unknown: 'Unknown',
  regressed: 'Regressed',
  overconfident: 'Overconfident'
};