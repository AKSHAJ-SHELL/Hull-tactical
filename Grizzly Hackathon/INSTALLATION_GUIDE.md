# Installation Guide

## Important Notes

⚠️ **This project uses `pnpm`, not `npm`!**

⚠️ **Firebase is already installed** - you don't need to install it again.

## Project Structure

This is a monorepo with the following structure:
- `frontend/ui/` - React frontend (uses pnpm)
- `frontend/server/` - Backend server
- `frontend/` - Root workspace (uses pnpm)

## Installing Dependencies

### For the Frontend UI:
```powershell
cd frontend/ui
pnpm install
```

### For the Entire Project:
```powershell
cd frontend
pnpm install
```

## Firebase Setup

Firebase is already installed in `frontend/ui/package.json`. You don't need to install it separately.

### To use Firebase Emulator (Recommended for Development):

1. Start the emulator:
```powershell
cd "C:\Users\vijay\Grizzly Hackathon"
firebase emulators:start --only auth
```

2. The app will automatically connect to the emulator when it detects demo Firebase config.

## Common Issues

### Error: "Could not resolve dependency: framer-motion"

This happens if you:
- Run `npm install` instead of `pnpm install`
- Run install commands in the wrong directory
- Have conflicting package managers

**Solution:**
1. Make sure you're in the correct directory (`frontend/ui` for UI, `frontend` for workspace)
2. Use `pnpm install` not `npm install`
3. If you see `package-lock.json` in root, delete it (this project uses `pnpm-lock.yaml`)

### Error: "Firebase API key not valid"

**Solution:** Use the Firebase emulator (see above) or set up a real Firebase project.

## Running the Development Server

```powershell
cd frontend/ui
pnpm run dev
```

Or from the workspace root:
```powershell
cd frontend
pnpm run dev
```

