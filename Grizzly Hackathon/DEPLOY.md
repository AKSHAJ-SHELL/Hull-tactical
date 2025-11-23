# Firebase Hosting Deployment Guide

## Prerequisites

1. ✅ Firebase project created: `grizzly-hackatho`
2. ✅ Firebase configuration updated in `frontend/ui/src/lib/firebase-config.json`
3. ✅ Firebase Hosting configured in `firebase.json`

## Step 1: Login to Firebase

```powershell
firebase login
```

This will open a browser window for you to sign in with your Google account.

## Step 2: Build Your Frontend

Before deploying, you need to build the production version of your app:

```powershell
cd frontend/ui
pnpm run build
```

This creates the `dist` folder with optimized production files.

## Step 3: Deploy to Firebase Hosting

From the project root directory:

```powershell
cd "C:\Users\vijay\Grizzly Hackathon"
firebase deploy --only hosting
```

## Step 4: View Your Deployed App

After deployment, your app will be available at:
- **Primary URL**: https://grizzly-hackatho.web.app
- **Alternative URL**: https://grizzly-hackatho.firebaseapp.com

## Quick Deploy Script

You can also create a deploy script. Here's a one-liner:

```powershell
cd frontend/ui && pnpm run build && cd ../.. && firebase deploy --only hosting
```

## Firebase Hosting Configuration

The hosting is configured in `firebase.json`:
- **Public directory**: `frontend/ui/dist` (Vite build output)
- **SPA routing**: All routes redirect to `index.html` for client-side routing
- **Caching**: Static assets (JS, CSS, images) are cached for 1 year

## Troubleshooting

### Error: "No Firebase project active"
Make sure `.firebaserc` has the correct project ID: `grizzly-hackatho`

### Error: "Build directory not found"
Run `pnpm run build` in `frontend/ui` first to create the `dist` folder.

### Error: "Not logged in"
Run `firebase login` to authenticate.

## Updating Your Deployment

To update your deployed app:
1. Make your changes
2. Build: `cd frontend/ui && pnpm run build`
3. Deploy: `firebase deploy --only hosting`

## Environment Variables for Production

For production, make sure your API endpoints are configured correctly. The frontend uses relative paths by default, but you may need to set `VITE_API_URL` in your build process if your backend is hosted elsewhere.

