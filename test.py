from app.config import get_settings

settings = get_settings()

print("=" * 60)
print("🔑 Environment Variables Check")
print("=" * 60)

# Check if keys are loaded (show first/last chars only for security)
gemini_key = settings.GEMINI_API_KEY
supabase_url = settings.SUPABASE_URL
supabase_key = settings.SUPABASE_KEY

print(f"✅ GEMINI_API_KEY: {gemini_key[:10]}...{gemini_key[-5:]}")
print(f"✅ SUPABASE_URL: {supabase_url}")
print(f"✅ SUPABASE_KEY: {supabase_key[:10]}...{supabase_key[-5:]}")
print(f"✅ GEMINI_MODEL: {settings.GEMINI_MODEL}")
print("=" * 60)