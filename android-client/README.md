# MVR Android Client

Android Kotlin client for the MVR Django meal API.

## Features

- JWT login through `POST /api/token/`
- Authenticated meal list through `GET /meals/api/`
- Multipart meal creation through `POST /meals/api/`
- Photo selection and meal photo display
- Shared-preferences access-token storage

## Open in Android Studio

1. Open the `android-client` directory in Android Studio.
2. Let Gradle download the Android plugins and dependencies.
3. Start Django so it listens outside localhost:

```bash
cd django/mvr
python manage.py runserver 0.0.0.0:8000
```

4. The default `API_BASE_URL` is `http://10.0.2.2:8000/`, which works from the Android Emulator.

For a physical device, replace `10.0.2.2` in `app/build.gradle.kts` with the Kali computer LAN address, for example:

```kotlin
buildConfigField("String", "API_BASE_URL", "\"http://192.168.1.20:8000/\"")
```

Both the Android device and Django server must be on the same network.

## API credentials

Use an existing Django account username and password to sign in. The app sends the returned JWT as:

```text
Authorization: Bearer <access-token>
```

## Create a meal

1. Sign in.
2. Tap **Add**.
3. Enter meal type and ISO date/time.
4. Choose a photo.
5. Tap **Save**.

The Django `Meal` fields sent by the app are `meal_type`, `eaten_at`, and `photo`. The serializer assigns `user` from the authenticated request.
