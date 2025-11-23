# Enable Google Sign-In

Google sign-in is already implemented in the code. You just need to enable it in Firebase Console.

## Step 1: Enable Google Sign-In Provider

1. **Go to Firebase Console:**
   - Open: https://console.firebase.google.com/project/grizzly-hackatho/authentication/providers

2. **Click on "Google"** in the list of sign-in providers

3. **Enable Google:**
   - Toggle "Enable" to **ON**
   - Enter a **Project support email** (your email address)
   - Click **"Save"**

## Step 2: Configure OAuth Consent Screen (if prompted)

If this is your first time using Google OAuth, you may need to configure the OAuth consent screen:

1. You'll be redirected to Google Cloud Console
2. Fill in the required information:
   - **App name**: Grizzly Hackathon (or your app name)
   - **User support email**: Your email
   - **Developer contact information**: Your email
3. Click **"Save and Continue"**
4. Add scopes (if needed):
   - `email`
   - `profile`
   - `openid`
5. Add test users (optional for development)
6. Review and submit

## Step 3: Verify Authorized Domains

1. Go to: https://console.firebase.google.com/project/grizzly-hackatho/authentication/settings
2. Scroll to **"Authorized domains"**
3. Make sure these are listed:
   - `localhost` (for development)
   - `grizzly-hackatho.firebaseapp.com` (automatically added)
   - `grizzly-hackatho.web.app` (automatically added)
   - Your custom domain (if you have one)

## Step 4: Test Google Sign-In

1. **Refresh your app**
2. Click the **"Sign in with Google"** button
3. Select your Google account
4. Grant permissions if prompted
5. You should be signed in!

## Troubleshooting

### Error: "Popup blocked"
- **Solution**: Allow popups for your site in browser settings

### Error: "Unauthorized domain"
- **Solution**: Add your domain to authorized domains in Firebase Console

### Error: "Operation not allowed"
- **Solution**: Make sure Google sign-in is enabled in Firebase Console

### Error: "OAuth consent screen not configured"
- **Solution**: Complete the OAuth consent screen setup in Google Cloud Console

## Direct Links

- **Enable Google Sign-In**: https://console.firebase.google.com/project/grizzly-hackatho/authentication/providers
- **Authorized Domains**: https://console.firebase.google.com/project/grizzly-hackatho/authentication/settings
- **OAuth Consent Screen**: https://console.cloud.google.com/apis/credentials/consent

## Features

Once enabled, users can:
- ✅ Sign in with their Google account
- ✅ Sign up with Google (creates account automatically)
- ✅ Link Google account to existing anonymous account
- ✅ Switch between email/password and Google sign-in

