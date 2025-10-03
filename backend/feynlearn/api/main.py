"""
FastAPI application for FeynLearn knowledge tracking system.
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from feynlearn.api.routes import admin, analysis, claims, dewey, prompts, search, sessions, visualization, import_routes, housekeeping

app = FastAPI(
    title="FeynLearn API",
    description="API for FeynLearn knowledge tracking system",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sessions.router, prefix="/api", tags=["sessions"])
app.include_router(visualization.router, prefix="/api/visualization", tags=["visualization"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])
app.include_router(claims.router, prefix="/api", tags=["claims"])
app.include_router(dewey.router, prefix="/api/dewey", tags=["dewey"])
app.include_router(prompts.router, prefix="/api", tags=["prompts"])
app.include_router(search.router, prefix="/api", tags=["search"])
app.include_router(import_routes.router, prefix="/api", tags=["import"])
app.include_router(housekeeping.router, prefix="/api/housekeeping", tags=["housekeeping"])
app.include_router(admin.router, tags=["admin"])

@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}

# Serve frontend static files
frontend_dist = Path(__file__).parent.parent.parent.parent / "frontend" / "dist"

if frontend_dist.exists():
    # Mount static assets (JS, CSS, images)
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")
    
    # Serve index.html for all other routes (SPA routing)
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve the React SPA"""
        # If requesting a file that exists, serve it
        file_path = frontend_dist / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        # Otherwise serve index.html (for client-side routing)
        return FileResponse(frontend_dist / "index.html")
else:
    @app.get("/")
    def root():
        return {
            "message": "FeynLearn API",
            "docs": "/docs",
            "note": "Frontend not built. Run: cd frontend && npm run build"
        }