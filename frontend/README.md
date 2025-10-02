# FeynLearn Frontend

Interactive React-based visualization for the FeynLearn knowledge tracking system.

## Overview

This frontend application provides an interactive knowledge cloud visualization using D3.js, allowing users to explore their learning progress based on the Feynman Technique. The visualization displays Dewey Decimal categories as nodes, sized by claim count and colored by knowledge state.

## Features

- **Interactive Knowledge Cloud**: D3.js force-directed graph showing knowledge categories
- **Prompt Generation System** 🆕: Generate ready-to-use prompts for various learning scenarios
- **Search Functionality** 🆕: Search through claims with statistics and filtering
- **Filtering System**: Filter by Dewey category, knowledge state, date range, confidence level, and error type
- **Timeline Navigation**: Navigate through learning sessions over time with play/pause functionality
- **Detail Panel**: View detailed statistics and claims for selected categories
- **Statistics Dashboard**: Overall learning statistics and progress tracking
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Single-Server Setup** 🆕: Served from the same backend server (no separate dev server needed)

## Technology Stack

- **React 18**: UI framework
- **D3.js v7**: Data visualization
- **Vite**: Build tool and dev server
- **Axios**: HTTP client for API requests

## Installation

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Ensure the backend API is running at `http://localhost:8000`

## Quick Start (Recommended)

The easiest way to run FeynLearn is using the single-server setup:

```bash
# From the backend directory
cd backend
feynlearn serve
```

This will:
1. Automatically build the frontend if needed
2. Start the backend server
3. Serve the frontend from the same server
4. Open your browser to `http://localhost:8000`

## Development (Separate Frontend Server)

If you need to develop the frontend separately with hot reload:

```bash
# Terminal 1: Start backend
cd backend
feynlearn serve --no-browser

# Terminal 2: Start frontend dev server
cd frontend
npm run dev
```

The dev server will be available at `http://localhost:5173` with:
- Hot module replacement (HMR)
- Proxy to backend API at `/api`
- Fast refresh for React components

## Building for Production

Build the application:
```bash
npm run build
```

Preview the production build:
```bash
npm run preview
```

The built files will be in the `dist/` directory.

## Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── KnowledgeCloud.jsx    # D3.js visualization
│   │   ├── PromptPanel.jsx       # 🆕 Prompt generation UI
│   │   ├── SearchPanel.jsx       # 🆕 Search interface
│   │   ├── Filters.jsx           # Filter controls
│   │   ├── Timeline.jsx          # Timeline navigation
│   │   ├── DetailPanel.jsx       # Category details
│   │   ├── Legend.jsx            # Visualization legend
│   │   ├── ClaimList.jsx         # Claims display
│   │   └── StatsPanel.jsx        # Statistics dashboard
│   ├── services/            # API integration
│   │   └── api.js                # API client (with prompt & search methods)
│   ├── utils/               # Utility functions
│   │   ├── clipboard.js          # 🆕 Clipboard utilities
│   │   ├── colors.js             # Color definitions
│   │   └── formatters.js         # Data formatters
│   ├── App.jsx              # Main application component
│   ├── App.css              # Application styles
│   ├── main.jsx             # Application entry point
│   └── index.css            # Global styles
├── dist/                    # Built files (generated)
├── index.html               # HTML template
├── vite.config.js           # Vite configuration
└── package.json             # Dependencies and scripts
```

## Component Overview

### KnowledgeCloud
The main D3.js visualization component that renders the knowledge graph:
- Force-directed layout with draggable nodes
- Zoom and pan functionality
- Node size based on claim count
- Node color based on knowledge state
- Interactive tooltips
- Click to view details

### Filters
Filter panel for refining the visualization:
- Dewey category selection
- Knowledge state checkboxes
- Date range picker
- Confidence level slider
- Error type selection

### Timeline
Timeline navigation component:
- Horizontal slider for time navigation
- Play/pause animation
- Group by day/week/month
- Session count display

### DetailPanel
Detailed view for selected categories:
- Category information
- Statistics (claims, accuracy, confidence)
- Claims list with expandable details
- Recent sessions

### Legend
Interactive legend explaining the visualization:
- Knowledge state colors
- Node size explanation
- Interaction instructions
- Click to filter by state

### StatsPanel
Overall statistics dashboard:
- Total sessions and claims
- Accuracy metrics
- Knowledge state distribution
- Most studied areas
- Recent activity

### ClaimList
Display and manage claims:
- True/false indicators
- Confidence bars
- Expandable details
- Error type and corrections

### PromptPanel 🆕
Generate learning prompts for various scenarios:
- **Feynman Technique**: Start a new learning session
- **Exploration**: Discover completely new topics
- **Expansion**: Deepen knowledge in a specific domain
- **Socratic Questions**: Correct misconceptions through guided questioning
- **Research**: Fill knowledge gaps systematically
- One-click copy to clipboard
- Preview generated prompts
- Domain selection for targeted prompts

### SearchPanel 🆕
Search and analyze your knowledge claims:
- Full-text search across all claims
- Real-time statistics (accuracy, domain breakdown)
- Filter by true/false claims
- Generate prompts from search results
- Select multiple claims for Socratic questioning
- Domain-specific research prompts

## API Integration

The frontend communicates with the backend API at `http://localhost:8000/api`:

### Core Endpoints
- `GET /api/sessions` - List learning sessions
- `GET /api/sessions/{id}` - Get session details
- `GET /api/visualization/tree` - Get knowledge tree
- `GET /api/visualization/stats` - Get overall statistics
- `GET /api/visualization/timeline` - Get timeline data
- `GET /api/dewey/categories` - Get Dewey categories
- `GET /api/dewey/{code}/stats` - Get category statistics
- `GET /api/claims` - List claims with filters
- `GET /api/analysis/progress` - Get learning progress
- `GET /api/analysis/regressions` - Get regressions

### Prompt Endpoints 🆕
- `GET /api/prompts/feynman` - Get Feynman technique prompt
- `GET /api/prompts/exploration` - Get exploration prompt
- `GET /api/prompts/expansion/{dewey}` - Get expansion prompt
- `POST /api/prompts/socratic` - Get Socratic questioning prompt
- `GET /api/prompts/research/{dewey}` - Get research prompt

### Search Endpoints 🆕
- `GET /api/search/claims?q={query}` - Search claims by text
- `GET /api/search/stats?q={query}` - Get search statistics

## Styling

The application uses CSS custom properties (variables) for theming:
- Consistent color scheme
- Responsive design with breakpoints
- Smooth transitions and animations
- Accessible focus states

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance Considerations

- D3.js simulation is optimized for 60fps
- Components use React.memo where appropriate
- Lazy loading for large datasets
- Debounced filter updates
- Efficient re-renders with proper dependencies

## Accessibility

- Semantic HTML elements
- ARIA labels for interactive elements
- Keyboard navigation support
- Focus management
- Color contrast compliance

## Troubleshooting

### API Connection Issues
- Ensure backend is running at `http://localhost:8000`
- Check browser console for CORS errors
- Verify proxy configuration in `vite.config.js`

### Visualization Not Rendering
- Check browser console for D3.js errors
- Ensure data is being fetched successfully
- Verify SVG container dimensions

### Performance Issues
- Reduce number of visible nodes with filters
- Check browser performance tools
- Ensure hardware acceleration is enabled

## Clipboard Functionality

The application includes robust clipboard support:
- **Modern API**: Uses `navigator.clipboard` when available
- **Fallback**: Automatic fallback for older browsers
- **Toast Notifications**: Visual feedback for copy operations
- **Error Handling**: Graceful handling of clipboard failures

## Usage Tips

### Generating Prompts
1. Click any prompt button in the PromptPanel
2. The prompt is automatically copied to your clipboard
3. Paste into your preferred LLM (ChatGPT, Claude, etc.)
4. Follow the prompt instructions for structured learning

### Searching Claims
1. Click the "🔍 Search" button in the header
2. Type your search query
3. View matching claims with statistics
4. Select false claims and generate Socratic prompts
5. Or generate research prompts for specific domains

### Best Practices
- Use **Feynman prompts** to start learning new topics
- Use **Expansion prompts** to deepen existing knowledge
- Use **Socratic prompts** to correct misconceptions
- Use **Research prompts** to fill knowledge gaps systematically
- Use **Search** to find and review specific claims

## Future Enhancements

Potential improvements for future versions:
- Prompt history and favorites
- Custom prompt templates
- Advanced search filters
- Real-time updates via WebSocket
- Export visualization as image/PDF
- Advanced analytics and insights
- Collaborative features
- Custom themes

## Contributing

When contributing to the frontend:
1. Follow React best practices
2. Use functional components with hooks
3. Keep components modular and reusable
4. Add PropTypes or TypeScript types
5. Write meaningful commit messages
6. Test on multiple browsers

## License

Part of the FeynLearn project.

---

**Last Updated**: 2025-10-02T16:36:00Z