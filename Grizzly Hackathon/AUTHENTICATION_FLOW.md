# Authentication Flow Documentation

This document explains how authentication works in the application, from sign up/sign in to user creation in the database.

## Overview

The application uses **Supabase** for authentication and automatically syncs user data to the **PostgreSQL database** when users sign up or sign in.

## Authentication Flow

### 1. User Signs Up / Signs In

When a user signs up or signs in through the frontend:

1. **Frontend** (`frontend/ui/src/components/login-form.tsx`):
   - User enters credentials (email/password or OAuth)
   - Calls `supabase.auth.signUp()` or `supabase.auth.signInWithPassword()`
   - Supabase handles authentication and returns a session with JWT token

2. **Automatic Sync** (`frontend/ui/src/components/login-form.tsx`):
   - After successful authentication, calls `syncUser()` API endpoint
   - This ensures the user is created in the database immediately

### 2. User Profile Sync

The auth context automatically syncs user data:

1. **Auth State Change** (`frontend/ui/src/lib/auth-context.tsx`):
   - Listens to Supabase auth state changes via `onAuthStateChange`
   - When `SIGNED_IN` event fires, automatically calls `fetchUserProfile()` with `shouldSync: true`
   - This triggers the sync process

2. **Backend Sync** (`frontend/server/src/api.ts`):
   - `POST /api/v1/protected/sync` endpoint
   - The auth middleware automatically creates/updates the user when verifying the token
   - Returns the user profile from the database

### 3. Backend Authentication Middleware

Every protected API request goes through authentication:

1. **Token Verification** (`frontend/server/src/middleware/auth.ts`):
   - Extracts JWT token from `Authorization: Bearer <token>` header
   - Verifies token with Supabase using `verifySupabaseToken()`
   - Extracts user information (id, email, metadata)

2. **User Creation/Update** (`frontend/server/src/middleware/auth.ts`):
   - Uses database upsert to create or update user:
     ```typescript
     await db.insert(users)
       .values({
         id: userId,
         email: email,
         display_name: displayName,
         photo_url: photoUrl,
       })
       .onConflictDoUpdate({
         target: users.id,
         set: {
           email: email,
           display_name: displayName,
           photo_url: photoUrl,
           updated_at: new Date(),
         },
       });
     ```
   - This ensures the user always exists in the database when authenticated

3. **User Context**:
   - Sets the user in the request context
   - Protected routes can access user via `c.get('user')`

## API Endpoints

### Protected Endpoints (Require Authentication)

All protected endpoints require a valid Supabase JWT token in the `Authorization` header:

```
Authorization: Bearer <supabase_jwt_token>
```

#### `GET /api/v1/protected/me`
- Returns current user profile
- Automatically creates user in database if doesn't exist (via middleware)

#### `POST /api/v1/protected/sync`
- Explicitly syncs user from Supabase to database
- Useful for ensuring user exists after sign up
- Returns user profile

#### `PUT /api/v1/protected/me`
- Updates user profile (display_name, photo_url)
- Requires authentication

## User Data Flow

```
┌─────────────┐
│   Supabase  │
│  (Auth)     │
└──────┬──────┘
       │
       │ JWT Token
       ▼
┌─────────────┐
│  Frontend   │
│  (React)    │
└──────┬──────┘
       │
       │ API Request with Token
       ▼
┌─────────────┐
│  Backend    │
│  Middleware │
└──────┬──────┘
       │
       │ Verify Token & Upsert User
       ▼
┌─────────────┐
│ PostgreSQL  │
│  Database   │
└─────────────┘
```

## Key Components

### Frontend

1. **`frontend/ui/src/lib/supabase.ts`**
   - Supabase client configuration
   - Handles session management

2. **`frontend/ui/src/lib/auth-context.tsx`**
   - React context for authentication state
   - Listens to Supabase auth changes
   - Automatically syncs user profile

3. **`frontend/ui/src/components/login-form.tsx`**
   - Sign up / sign in UI
   - Calls Supabase auth methods
   - Triggers user sync after authentication

4. **`frontend/ui/src/lib/serverComm.ts`**
   - API client functions
   - Includes Supabase JWT token in requests
   - `syncUser()` function for explicit sync

### Backend

1. **`frontend/server/src/lib/supabase-auth.ts`**
   - Supabase admin client
   - `verifySupabaseToken()` function
   - Verifies JWT tokens from Supabase

2. **`frontend/server/src/middleware/auth.ts`**
   - Authentication middleware
   - Verifies tokens
   - Creates/updates users in database
   - Sets user in request context

3. **`frontend/server/src/api.ts`**
   - API route definitions
   - Protected routes with auth middleware
   - User profile endpoints

## Database Schema

The `users` table structure:

```sql
CREATE TABLE app.users (
  id TEXT PRIMARY KEY,              -- Supabase user ID
  email TEXT UNIQUE,                 -- User email (nullable for anonymous)
  display_name TEXT,                 -- Display name from metadata
  photo_url TEXT,                    -- Profile photo URL
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

## Testing the Flow

1. **Sign Up**:
   ```typescript
   // User signs up via frontend
   const { data } = await supabase.auth.signUp({ email, password })
   // User is automatically created in database via middleware on first API call
   ```

2. **Sign In**:
   ```typescript
   // User signs in via frontend
   const { data } = await supabase.auth.signInWithPassword({ email, password })
   // User is automatically synced to database
   ```

3. **API Request**:
   ```typescript
   // Any protected API call automatically creates/updates user
   const response = await fetch('/api/v1/protected/me', {
     headers: {
       'Authorization': `Bearer ${session.access_token}`
     }
   })
   ```

## Troubleshooting

### User not created in database
- Check that Supabase credentials are configured
- Verify token is being sent in Authorization header
- Check backend logs for authentication errors
- Ensure database connection is working

### Profile not syncing
- Check that `syncUser()` is called after sign up/sign in
- Verify auth state change listener is working
- Check network tab for API errors

### Token verification failing
- Ensure `SUPABASE_SERVICE_ROLE_KEY` is set in backend `.env`
- Verify token hasn't expired
- Check Supabase project URL is correct

