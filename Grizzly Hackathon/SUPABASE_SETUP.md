# Supabase Authentication Setup

This project uses Supabase for authentication. Follow these steps to set it up:

## Step 1: Create a Supabase Project

1. Go to [Supabase](https://supabase.com) and sign in
2. Click "New Project"
3. Fill in your project details:
   - **Name**: Your project name
   - **Database Password**: Choose a strong password (save this!)
   - **Region**: Choose the closest region
4. Click "Create new project"
5. Wait for the project to be provisioned (takes 1-2 minutes)

## Step 2: Get Your Supabase Credentials

1. In your Supabase project dashboard, go to **Settings** → **API**
2. You'll need these values:
   - **Project URL** (e.g., `https://xxxxx.supabase.co`)
   - **anon/public key** (starts with `eyJ...`)
   - **service_role key** (starts with `eyJ...`) - **Keep this secret!**

## Step 3: Configure Environment Variables

### Frontend (`.env.local` in `frontend/ui/`)

Create or update `frontend/ui/.env.local`:

```bash
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your_anon_key_here
VITE_ALLOW_ANONYMOUS_USERS=true
```

### Backend (`.env` in project root)

Add to your `.env` file:

```bash
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

**⚠️ Important**: Never commit the service role key to version control!

## Step 4: Configure Supabase Authentication

1. In Supabase Dashboard, go to **Authentication** → **Providers**
2. Enable the providers you want:
   - **Email**: Already enabled by default
   - **Google**: Enable and configure OAuth credentials
3. Configure **Site URL**:
   - Go to **Authentication** → **URL Configuration**
   - Add your redirect URLs:
     - `http://localhost:5173/auth/callback` (development)
     - `https://yourdomain.com/auth/callback` (production)

## Step 5: Enable Google OAuth (Optional)

If you want Google sign-in:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create OAuth 2.0 credentials
3. Add authorized redirect URIs:
   - `https://your-project-id.supabase.co/auth/v1/callback`
4. Copy Client ID and Client Secret
5. In Supabase Dashboard → **Authentication** → **Providers** → **Google**:
   - Enable Google provider
   - Paste Client ID and Client Secret
   - Save

## Step 6: Test Authentication

1. Start your frontend: `cd frontend/ui && pnpm dev`
2. Navigate to the login page
3. Try signing up with email/password
4. Check your email for confirmation (if email confirmation is enabled)
5. Try Google sign-in (if configured)

## Troubleshooting

### "Invalid API key" error
- Check that `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` are set correctly
- Make sure there are no extra spaces or quotes in the `.env.local` file

### OAuth redirect not working
- Verify redirect URLs are configured in Supabase Dashboard
- Check that the callback URL matches exactly: `/auth/callback`

### "Token verification failed" in backend
- Ensure `SUPABASE_SERVICE_ROLE_KEY` is set in backend `.env`
- The service role key is different from the anon key

## Security Notes

- **Anon Key**: Safe to expose in frontend code (has Row Level Security)
- **Service Role Key**: **NEVER** expose in frontend - only use in backend
- Always use environment variables, never hardcode keys
- Enable Row Level Security (RLS) on your Supabase tables for production

## Next Steps

After authentication is working:
1. Set up Row Level Security policies in Supabase
2. Configure user profiles table if needed
3. Set up email templates in Supabase Dashboard
4. Configure password reset flows

