"""
Restaurant API package - Sample restaurant API implementation.
This package contains the FastAPI-based restaurant API that serves
menu data, handles orders, and manages restaurant information.
"""

from .menu_api import app

__all__ = ['app']