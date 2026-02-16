#!/usr/bin/env python3
"""Quick test of voice features."""

print("Testing Voice Service...\n")

# Test 1: Import voice service
print("1. Testing import...")
try:
    from services.voice_service import voice_service
    print("   ✅ Voice service imported\n")
except Exception as e:
    print(f"   ❌ Import failed: {e}\n")
    exit(1)

# Test 2: Test TTS
print("2. Testing text-to-speech...")
try:
    # Start TTS worker
    voice_service.start_tts_worker()
    print("   ✅ TTS worker started")

    # Test speech
    print("   🔊 Speaking: 'Hello from Kitchen Assistant'")
    voice_service.speak("Hello from Kitchen Assistant", async_mode=False)
    print("   ✅ TTS working\n")
except Exception as e:
    print(f"   ⚠️  TTS test failed: {e}\n")

# Test 3: Test welcome message
print("3. Testing welcome message...")
try:
    test_user = {
        'display_name': 'Test User',
        'total_points': 42
    }
    print("   🔊 Speaking welcome message...")
    voice_service.welcome_user(test_user)
    print("   ✅ Welcome message working\n")
except Exception as e:
    print(f"   ⚠️  Welcome test failed: {e}\n")

# Test 4: Test command processing
print("4. Testing command processing...")
commands_to_test = [
    "complete brush teeth",
    "what's my score",
    "show leaderboard",
    "help"
]

for cmd in commands_to_test:
    try:
        action = voice_service.process_command(cmd)
        print(f"   ✅ '{cmd}' → {action['action']}")
    except Exception as e:
        print(f"   ❌ '{cmd}' failed: {e}")

print("\n" + "="*60)
print("✅ Voice service tests complete!")
print("="*60)
print("\nYou should have heard:")
print("  1. 'Hello from Kitchen Assistant'")
print("  2. A time-based greeting with points")
print("\nIf you didn't hear anything, check:")
print("  - macOS volume is turned up")
print("  - System Preferences → Sound → Output")
print("  - No headphones preventing speaker output")
print("="*60)
