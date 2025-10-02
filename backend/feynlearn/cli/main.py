"""
FeynLearn CLI

Command-line interface for the FeynLearn system.
"""

import logging
from pathlib import Path

import click

from feynlearn.import_engine import SessionImporter, ValidationError, DuplicateSessionError
from feynlearn.storage import get_session, init_database, SessionRepository

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
def cli():
    """FeynLearn - Feynman Technique Learning System"""
    pass


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--validate-only', is_flag=True, help='Validate without importing')
@click.option('--skip-duplicates', is_flag=True, help='Skip duplicate sessions')
def import_session(file_path, validate_only, skip_duplicates):
    """Import a learning session from JSON file"""
    try:
        file_path = Path(file_path)
        importer = SessionImporter()
        
        if validate_only:
            click.echo(f"Validating {file_path}...")
            importer.validate_only(file_path)
            click.echo(click.style("✓ Validation successful", fg='green'))
        else:
            click.echo(f"Importing session from {file_path}...")
            session_id = importer.import_session(file_path, skip_duplicates)
            click.echo(click.style(f"✓ Successfully imported session {session_id}", fg='green'))
    
    except ValidationError as e:
        click.echo(click.style(f"✗ Validation error: {e}", fg='red'), err=True)
        raise click.Abort()
    except DuplicateSessionError as e:
        click.echo(click.style(f"✗ Duplicate session: {e}", fg='red'), err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Import failed")
        raise click.Abort()


@cli.command()
@click.argument('directory', type=click.Path(exists=True))
@click.option('--skip-duplicates', is_flag=True, default=True, help='Skip duplicate sessions')
def import_directory(directory, skip_duplicates):
    """Import all JSON files from a directory"""
    try:
        directory = Path(directory)
        importer = SessionImporter()
        
        click.echo(f"Importing sessions from {directory}...")
        
        # Get list of JSON files first
        json_files = list(directory.glob("*.json"))
        
        if not json_files:
            click.echo(click.style("No JSON files found in directory", fg='yellow'))
            return
        
        click.echo(f"Found {len(json_files)} JSON files")
        
        # Import with progress bar
        imported_ids = []
        errors = []
        
        with click.progressbar(json_files, label='Importing') as files:
            for json_file in files:
                try:
                    session_id = importer.import_session(json_file, skip_duplicates)
                    imported_ids.append(session_id)
                except DuplicateSessionError:
                    # Silently skip duplicates when skip_duplicates is True
                    pass
                except Exception as e:
                    errors.append((json_file.name, str(e)))
        
        # Display summary
        click.echo()
        click.echo(click.style(f"✓ Successfully imported {len(imported_ids)} sessions", fg='green'))
        
        if errors:
            click.echo(click.style(f"✗ Failed to import {len(errors)} files:", fg='red'))
            for filename, error in errors:
                click.echo(f"  • {filename}: {error}")
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Directory import failed")
        raise click.Abort()


@cli.command()
@click.option('--dewey', help='Filter by Dewey code')
@click.option('--limit', type=int, default=10, help='Number of sessions to show')
def list_sessions(dewey, limit):
    """List learning sessions"""
    try:
        with get_session() as db_session:
            repo = SessionRepository(db_session)
            
            if dewey:
                sessions = repo.get_by_dewey(dewey, exact=False)
                # Apply limit manually for Dewey filtered results
                sessions = sessions[:limit]
                click.echo(f"Sessions for Dewey code {dewey}:")
            else:
                sessions = repo.get_all(limit=limit)
                click.echo(f"Recent sessions (limit: {limit}):")
            
            if not sessions:
                click.echo(click.style("No sessions found", fg='yellow'))
                return
            
            click.echo()
            for session in sessions:
                # Format timestamp
                timestamp = session.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                
                # Display session info
                click.echo(f"Session ID: {click.style(str(session.session_id), fg='cyan')}")
                click.echo(f"  Subject: {session.subject_title}")
                click.echo(f"  Dewey: {session.dewey_decimal}")
                click.echo(f"  Timestamp: {timestamp}")
                click.echo(f"  Claims: {len(session.claims)} "
                          f"(True: {sum(1 for c in session.claims if c.is_true)}, "
                          f"False: {sum(1 for c in session.claims if not c.is_true)})")
                click.echo(f"  Unknown Facts: {len(session.unknown_facts)}")
                click.echo()
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("List sessions failed")
        raise click.Abort()


@cli.command()
@click.argument('session_id')
def show_session(session_id):
    """Show details of a specific session"""
    try:
        with get_session() as db_session:
            repo = SessionRepository(db_session)
            session = repo.get_by_id(session_id)
            
            if not session:
                click.echo(click.style(f"Session {session_id} not found", fg='red'), err=True)
                raise click.Abort()
            
            # Display session header
            click.echo(click.style("=" * 70, fg='cyan'))
            click.echo(click.style(f"Session: {session.subject_title}", fg='cyan', bold=True))
            click.echo(click.style("=" * 70, fg='cyan'))
            click.echo()
            
            # Basic info
            click.echo(f"Session ID: {session.session_id}")
            click.echo(f"Dewey Decimal: {session.dewey_decimal}")
            click.echo(f"Timestamp: {session.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo(f"Session Type: {session.metadata.session_type}")
            click.echo()
            
            # Subject hierarchy
            if session.subject_hierarchy:
                click.echo(click.style("Subject Hierarchy:", bold=True))
                for level in session.subject_hierarchy:
                    click.echo(f"  • {level}")
                click.echo()
            
            # Claims
            if session.claims:
                click.echo(click.style(f"Claims ({len(session.claims)}):", bold=True))
                for i, claim in enumerate(session.claims, 1):
                    status = click.style("✓ TRUE", fg='green') if claim.is_true else click.style("✗ FALSE", fg='red')
                    click.echo(f"\n{i}. {status} [{claim.confidence.upper()}]")
                    click.echo(f"   {claim.text}")
                    if not claim.is_true and claim.error_type:
                        click.echo(f"   Error Type: {claim.error_type}")
                    if claim.correct_version:
                        click.echo(f"   Correct: {claim.correct_version}")
                    if claim.reasoning_gap:
                        click.echo(f"   Reasoning Gap: {claim.reasoning_gap}")
                click.echo()
            
            # Unknown facts
            if session.unknown_facts:
                click.echo(click.style(f"Unknown Facts ({len(session.unknown_facts)}):", bold=True))
                for i, fact in enumerate(session.unknown_facts, 1):
                    click.echo(f"\n{i}. {fact.description}")
                click.echo()
            
            
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Show session failed")
        raise click.Abort()


@cli.command()
def init_db():
    """Initialize the database"""
    try:
        click.echo("Initializing database...")
        init_database()
        click.echo(click.style("✓ Database initialized successfully", fg='green'))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Database initialization failed")
        raise click.Abort()


@cli.command()
@click.confirmation_option(prompt='Are you sure you want to delete all data?')
def clear():
    """Clear all sessions and data from the database"""
    try:
        click.echo("Clearing database...")
        
        with get_session() as session:
            repo = SessionRepository(session)
            sessions = repo.get_all()
            
            count = len(sessions)
            for s in sessions:
                repo.delete(str(s.session_id))
            
            click.echo(click.style(f"✅ Deleted {count} sessions", fg="green"))
        
        click.echo(click.style("Database is now empty!", fg="green", bold=True))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Clear database failed")
        raise click.Abort()


@cli.command()
def status():
    """Check FeynLearn installation status"""
    import sys
    from pathlib import Path
    
    click.echo("\n" + "="*60)
    click.echo(click.style("🎓 FeynLearn Status Check", fg='cyan', bold=True))
    click.echo("="*60 + "\n")
    
    # Check database
    db_path = Path("data/feynlearn.db")
    if db_path.exists():
        click.echo("✅ Database: " + click.style("Found", fg="green"))
        
        # Count sessions
        try:
            with get_session() as session:
                repo = SessionRepository(session)
                sessions = repo.get_all()
                click.echo(f"   Sessions: {len(sessions)}")
        except Exception as e:
            click.echo(f"   " + click.style(f"Error reading sessions: {e}", fg="yellow"))
    else:
        click.echo("❌ Database: " + click.style("Not found", fg="red"))
        click.echo("   Run: " + click.style("feynlearn init-db", fg="cyan"))
    
    # Check frontend build
    frontend_dist = Path(__file__).parent.parent.parent.parent / "frontend" / "dist"
    if frontend_dist.exists() and list(frontend_dist.glob("*.html")):
        click.echo("✅ Frontend: " + click.style("Built", fg="green"))
    else:
        click.echo("❌ Frontend: " + click.style("Not built", fg="red"))
        click.echo("   Will build automatically on first serve")
    
    click.echo("\n" + "="*60)
    click.echo("Ready to start: " + click.style("feynlearn serve", fg="cyan", bold=True))
    click.echo("="*60 + "\n")


@cli.command()
@click.option('--host', default='127.0.0.1', help='Host to bind to')
@click.option('--port', default=8000, type=int, help='Port to bind to')
@click.option('--reload', is_flag=True, help='Enable auto-reload for development')
@click.option('--no-build', is_flag=True, help='Skip frontend build')
@click.option('--no-browser', is_flag=True, help='Do not open browser automatically')
def serve(host, port, reload, no_build, no_browser):
    """Start FeynLearn application (builds frontend if needed)"""
    try:
        import subprocess
        import webbrowser
        import time
        
        # Build frontend if needed
        if not no_build:
            frontend_dir = Path(__file__).parent.parent.parent.parent / "frontend"
            dist_dir = frontend_dir / "dist"
            
            # Check if frontend needs building
            needs_build = not dist_dir.exists() or not list(dist_dir.glob("*.html"))
            
            if needs_build:
                click.echo(click.style("📦 Building frontend...", fg='cyan'))
                try:
                    result = subprocess.run(
                        ["npm", "run", "build"],
                        cwd=frontend_dir,
                        check=True,
                        capture_output=True,
                        text=True
                    )
                    click.echo(click.style("✓ Frontend built successfully", fg='green'))
                except subprocess.CalledProcessError as e:
                    click.echo(click.style(f"✗ Frontend build failed: {e.stderr}", fg='red'), err=True)
                    click.echo(click.style("Continuing without frontend...", fg='yellow'))
                except FileNotFoundError:
                    click.echo(click.style("✗ npm not found. Please install Node.js", fg='red'), err=True)
                    click.echo(click.style("Continuing without frontend...", fg='yellow'))
        
        # Print startup message
        url = f"http://{host}:{port}"
        click.echo()
        click.echo(click.style("=" * 60, fg='cyan'))
        click.echo(click.style("🎓 FeynLearn is starting...", fg='cyan', bold=True))
        click.echo(click.style("=" * 60, fg='cyan'))
        click.echo()
        click.echo(f"✨ Application ready at: {click.style(url, fg='green', bold=True)}")
        click.echo(f"📚 API documentation: {click.style(f'{url}/docs', fg='blue')}")
        click.echo()
        click.echo(click.style("💡 Press Ctrl+C to stop the server", fg='yellow'))
        click.echo()
        
        if reload:
            click.echo(click.style("⚠️  Auto-reload enabled (development mode)", fg='yellow'))
            click.echo()
        
        # Open browser after a short delay
        if not no_browser:
            def open_browser():
                time.sleep(1.5)  # Wait for server to start
                try:
                    webbrowser.open(url)
                except Exception:
                    pass  # Silently fail if browser can't be opened
            
            import threading
            browser_thread = threading.Thread(target=open_browser, daemon=True)
            browser_thread.start()
        
        # Start server
        import uvicorn
        uvicorn.run(
            "feynlearn.api.main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        click.echo()
        click.echo(click.style("👋 FeynLearn stopped", fg='cyan'))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'), err=True)
        logger.exception("Server failed to start")
        raise click.Abort()


if __name__ == '__main__':
    cli()