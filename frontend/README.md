# Agent Council Frontend

Lightweight vanilla JavaScript frontend for the Agent Council application.

## Technology Stack

- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Architecture**: Vanilla JavaScript (no framework)
- **Communication**: Fetch API + Server-Sent Events (SSE)

## Development

### Prerequisites

- Node.js 18+
- npm

### Setup

```bash
# Install dependencies
npm install

# Start development server (with API proxy)
npm run dev

# Open browser
# http://localhost:3000
```

The development server proxies API calls to `http://localhost:8000` (backend must be running).

### Building

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── api/             # API client and SSE stream
│   ├── components/      # Reusable UI components
│   ├── pages/           # Page components (Home, Session)
│   ├── state/           # State management
│   ├── styles/          # Tailwind CSS
│   ├── utils/           # Utility functions
│   ├── router.js        # Client-side routing
│   └── main.js          # Entry point
├── public/              # Static assets
├── index.html           # HTML entry point
├── Dockerfile           # Docker build
├── nginx.conf           # Nginx configuration
└── package.json
```

## Features

- **Council Selection**: Browse and select AI advisory councils
- **Moderator Selection**: Choose a moderator to guide the discussion
- **Live Streaming**: Real-time conversation updates via SSE
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Auto-reconnection**: Handles connection drops gracefully

## Docker

### Build

```bash
docker build -t agent-council-frontend .
```

### Run

```bash
docker run -p 3000:80 agent-council-frontend
```

### Docker Compose

See root `docker-compose.yml` for full stack deployment.

## API Integration

The frontend expects the backend API at `/api/v1`:

- `GET /api/v1/councils` - List councils
- `GET /api/v1/moderators` - List moderators
- `POST /api/v1/sessions` - Create session
- `GET /api/v1/sessions/{id}/stream` - Stream messages (SSE)

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 15+

## License

MIT