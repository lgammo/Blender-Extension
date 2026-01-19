# Blender LLM Addon - Testing Guide

## ✅ Prerequisites Complete
- [x] Requests module installed
- [x] Addon packaged: `blender_llm_addon.zip`

---

## 📦 Step 1: Install Addon in Blender

1. **Open Blender**
2. Go to: `Edit` → `Preferences` → `Add-ons`
3. Click `Install...` button (top right)
4. Navigate to: `D:\blender_addon\blender_llm_addon.zip`
5. Click `Install Add-on`
6. **Enable it**: Search "LLM" and check the checkbox ✓
7. Look for: "Blender LLM Assistant"

---

## 🔑 Step 2: Configure API Key

### Option A: In Blender UI (Recommended)
1. In Add-ons preferences, expand "Blender LLM Assistant"
2. Enter your API key:
   - **OpenAI**: Get from https://platform.openai.com/api-keys
   - **Anthropic**: Get from https://console.anthropic.com/
   - **Gemini**: Get from https://makersuite.google.com/app/apikey
3. Keys are saved automatically

### Option B: Environment Variable (Alternative)
```powershell
$env:OPENAI_API_KEY = "sk-your-key-here"
# Then start Blender from this PowerShell window
```

---

## 🎨 Step 3: Access the Panel

1. In **3D Viewport**, press `N` to open sidebar
2. Look for **"LLM"** tab on the right
3. You should see three panels:
   - **LLM Assistant** (main)
   - **Advanced Settings** (collapsed)
   - **Help & Examples** (collapsed)

---

## 🧪 Step 4: Run Test Commands

### Test 1: Simple Object Creation
```
Create a blue cube
```
**Expected**: A blue cube appears at origin

---

### Test 2: Object Manipulation
```
Create a red sphere at position (2, 0, 0)
```
**Expected**: Red sphere appears at x=2

---

### Test 3: Scene Cleanup
```
Delete all objects
```
**Expected**: Scene is cleared

---

### Test 4: Multiple Operations
```
Create 5 cubes in a row along the X axis
```
**Expected**: 5 cubes spaced along X axis

---

### Test 5: Modifiers
```
Create a cube and add a subdivision modifier with 2 levels
```
**Expected**: Smooth subdivided cube

---

### Test 6: Materials
```
Create a sphere with an emission material that glows green
```
**Expected**: Glowing green sphere

---

## 🛡️ Step 5: Test Safety Features

### Enable Preview Mode
1. Check **"Preview Code Before Execution"** in the panel
2. Enter: `Create a purple cube`
3. Click **"Generate & Execute"**
4. **Expected**: Code appears in preview box
5. Review the code
6. Click **"Execute"** to run it

---

### Test Blocked Operations (Should FAIL)
```
import os
```
**Expected**: Error "Blocked import 'os'"

```
open("/etc/passwd")
```
**Expected**: Error "Blocked built-in function 'open'"

---

## 🔍 Step 6: Check for Errors

### Console Output
- **Windows**: `Window` → `Toggle System Console`
- Look for errors or warnings
- Debug mode: Set `$env:LLM_DEBUG = "true"` before starting Blender

### Common Issues:

**"API key not configured"**
- Set API key in preferences or environment variable
- Restart Blender if using environment variables

**"requests module not found"**
- Reinstall: See Prerequisites section above

**"LLM API error: 401"**
- Invalid API key - check your key is correct

**"Code execution failed"**
- Check system console for details
- Try enabling preview mode to see generated code

---

## ✅ Success Criteria

- [x] Panel appears in sidebar
- [x] API key saves in preferences
- [x] Simple commands create objects
- [x] Preview mode shows generated code
- [x] Blocked operations are rejected
- [x] Errors show in Blender UI
- [x] No crashes or freezes

---

## 📊 Test Results Template

```
Test Date: _____________
Blender Version: _____________
API Provider: _____________

| Test | Status | Notes |
|------|--------|-------|
| Install addon | ✓/✗ | |
| Configure API | ✓/✗ | |
| Panel visible | ✓/✗ | |
| Create cube | ✓/✗ | |
| Create sphere | ✓/✗ | |
| Delete objects | ✓/✗ | |
| Add modifier | ✓/✗ | |
| Preview mode | ✓/✗ | |
| Block unsafe code | ✓/✗ | |
| Error handling | ✓/✗ | |
```

---

## 🐛 Reporting Issues

If something doesn't work:
1. Check system console for errors
2. Enable debug mode: `$env:LLM_DEBUG = "true"`
3. Note: Blender version, API provider, exact error message
4. Try with preview mode enabled to see generated code

---

## 🎯 Next Steps After Testing

- Try more complex commands
- Test different API providers
- Experiment with materials and modifiers
- Test with existing scenes
- Check performance with large operations

Good luck testing! 🚀
