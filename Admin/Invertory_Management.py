"""Compatibility launcher for the StoreFlow desktop inventory application."""

if __package__:
    from .Desktop_App import run_app
else:
    from Desktop_App import run_app


if __name__ == "__main__":
    run_app()
