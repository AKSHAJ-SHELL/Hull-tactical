# Backend Setup Guide

## Quick Start (Recommended)

### Option 1: Docker (Recommended)
```powershell
.\start-backend-docker.ps1
```

This is the easiest and most reliable method. It uses Python 3.11 which has full compatibility with all dependencies.

### Option 2: Local Python Setup

**Requirements:**
- Python 3.11 or 3.12 (Python 3.13 has compatibility issues with pydantic-core)
- pip and venv

**Steps:**
```powershell
.\start-backend.ps1
```

## Python Version Compatibility

| Python Version | Status | Notes |
|---------------|--------|-------|
| 3.11 | ✅ Fully Supported | Used in Docker container |
| 3.12 | ✅ Supported | Works with updated dependencies |
| 3.13 | ⚠️ Issues | pydantic-core build failures |

## Troubleshooting

### Issue: pydantic-core build fails
**Solution:** Use Docker or downgrade to Python 3.11/3.12

### Issue: Dependencies not installing
**Solution:** 
1. Update pip: `python -m pip install --upgrade pip setuptools wheel`
2. Try Docker instead: `.\start-backend-docker.ps1`

### Issue: uvicorn not found
**Solution:** Make sure virtual environment is activated and dependencies installed successfully

## Docker vs Local

| Feature | Docker | Local |
|---------|--------|-------|
| Python Version | 3.11 (fixed) | Your system version |
| Dependencies | Isolated | System-wide conflicts possible |
| Setup Complexity | Simple | Requires Python version management |
| Portability | High | Depends on system |
| Recommended | ✅ Yes | ⚠️ For development only |

