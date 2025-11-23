# Firebase Cloud Messaging (FCM) Setup

Firebase Cloud Messaging allows you to send push notifications to users. The FCM server key has been configured.

## What is the FCM Server Key?

The FCM server key (`FIREBASE_FCM_SERVER_KEY`) is used by your **backend server** to send push notifications to users' devices. This is different from the frontend Firebase config.

## Current Configuration

Your FCM server key has been added to `env.example`:
```
FIREBASE_FCM_SERVER_KEY=BJDxKt6nJ1djmr5Qi_ixzTyzjfo9tK8xNKtgZCuG4aE6y-1Bg-gmXr-KqkWXWKkI57oneomHhSd_MDgsY7kxOgo
```

## Usage

### Backend (Python/Flask)

To send push notifications from your backend, you'll need to:

1. **Add the key to your `.env` file:**
   ```env
   FIREBASE_FCM_SERVER_KEY=BJDxKt6nJ1djmr5Qi_ixzTyzjfo9tK8xNKtgZCuG4aE6y-1Bg-gmXr-KqkWXWKkI57oneomHhSd_MDgsY7kxOgo
   ```

2. **Install the FCM library:**
   ```bash
   pip install pyfcm
   # or
   pip install firebase-admin
   ```

3. **Example Python code to send notifications:**
   ```python
   from pyfcm import FCMNotification
   import os
   
   # Initialize FCM
   push_service = FCMNotification(api_key=os.getenv('FIREBASE_FCM_SERVER_KEY'))
   
   # Send notification
   registration_id = "user_device_token"  # Get this from frontend
   message_title = "Task Reminder"
   message_body = "Your task is due soon!"
   
   result = push_service.notify_single_device(
       registration_id=registration_id,
       message_title=message_title,
       message_body=message_body
   )
   ```

### Frontend (React)

The frontend needs to:
1. Request notification permission
2. Get the device token (FCM registration token)
3. Send the token to your backend
4. Receive and display notifications

**Example frontend setup:**
```typescript
import { getMessaging, getToken } from 'firebase/messaging';
import { app } from './firebase';

// Request permission and get token
const messaging = getMessaging(app);
const token = await getToken(messaging, {
  vapidKey: 'YOUR_VAPID_KEY' // Get from Firebase Console
});

// Send token to your backend
await fetch('/api/register-device', {
  method: 'POST',
  body: JSON.stringify({ token })
});
```

## Security Notes

⚠️ **Important:**
- The FCM server key is **server-side only** - never expose it in frontend code
- Keep it in `.env` file (not committed to git)
- Use it only in your backend API
- The key shown in `env.example` is a template - use your actual key in `.env`

## Getting Your VAPID Key (for Frontend)

For the frontend to receive notifications, you also need a VAPID key:

1. Go to Firebase Console: https://console.firebase.google.com/project/grizzly-hackatho/settings/cloudmessaging
2. Scroll to "Web configuration"
3. Copy the "Key pair" (VAPID key)
4. Add it to your frontend Firebase config

## Next Steps

1. ✅ FCM server key configured
2. ⏳ Add FCM server key to your `.env` file
3. ⏳ Install FCM library in backend (`pip install pyfcm` or `firebase-admin`)
4. ⏳ Implement notification sending in backend
5. ⏳ Set up frontend to receive notifications
6. ⏳ Get VAPID key for frontend

## Resources

- [FCM Documentation](https://firebase.google.com/docs/cloud-messaging)
- [FCM Server Key Location](https://console.firebase.google.com/project/grizzly-hackatho/settings/cloudmessaging)
- [Python FCM Library](https://github.com/olucurious/pyfcm)

