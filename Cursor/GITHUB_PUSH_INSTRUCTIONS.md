# GitHub Push Instructions

## Current Status

The repository has been prepared for GitHub push, but GitHub's secret scanning is blocking the push due to secrets found in old commits.

## Solution Options

### Option 1: Use GitHub Secret Scanning Bypass (Recommended for Quick Push)

GitHub provided bypass URLs in the error message. You can temporarily allow the secrets:

1. Visit these URLs (one for each secret type):
   - Azure Cosmos DB Key: https://github.com/richard-devbot/hackE-2025/security/secret-scanning/unblock-secret/35c6zuc0m7W6ncLVZLekuvZJcXm
   - Azure OpenAI Key: https://github.com/richard-devbot/hackE-2025/security/secret-scanning/unblock-secret/35c6zz7lb1urGIKwoTVyb1M2phh
   - Azure Form Recognizer Key: https://github.com/richard-devbot/hackE-2025/security/secret-scanning/unblock-secret/35c6zvxU1Psz53lxie1NtBhxW9g
   - Azure Storage Account Key: https://github.com/richard-devbot/hackE-2025/security/secret-scanning/unblock-secret/35c6zwqEvS3MukZLbWGWWgfY3Mp
   - Azure Communication Services Key: https://github.com/richard-devbot/hackE-2025/security/secret-scanning/unblock-secret/35c700PrN6uT1X1hIaJGNknXrvK

2. After allowing the secrets, run:
   ```bash
   git push github master --force
   ```

**Note**: These secrets are in old commits and have been redacted in current files. After pushing, consider rotating these Azure keys for security.

### Option 2: Create Fresh Repository (Clean Start)

If you prefer a clean history without secrets:

1. Create a new repository on GitHub
2. Copy only the current code (without git history):
   ```bash
   git checkout -b clean-main
   git add .
   git commit -m "Initial commit - clean version"
   git remote add github-new <new-repo-url>
   git push github-new clean-main
   ```

## What Has Been Done

✅ Created deployment configurations:
- `Cursor/frontend/vercel.json` - Vercel frontend config
- `Cursor/backend/render.yaml` - Render backend config
- `Cursor/docs/DEPLOYMENT.md` - Complete deployment guide

✅ Redacted secrets from current files:
- `Cursor/docs/env.md`
- `Cursor/docs/ENV_VERIFICATION.md`
- `Cursor/docs/ENV_SETUP.md`
- `Cursor/docs/ERRORS_FIXED.md`
- `inspect_cosmos_db.py`

✅ Updated `.gitignore` to exclude:
- Large video files (*.mp4)
- Personal notes (Richardson.md, Sreekanth.md)
- Test files with secrets

## Next Steps After Push

1. **Deploy Frontend to Vercel**:
   - Go to [vercel.com](https://vercel.com)
   - Import your GitHub repository
   - Set root directory to `Cursor/frontend`
   - Add environment variable: `NEXT_PUBLIC_API_BASE_URL` = your backend URL

2. **Deploy Backend to Render**:
   - Go to [render.com](https://render.com)
   - Create new Web Service
   - Connect GitHub repository
   - Set root directory to `Cursor/backend`
   - Configure environment variables (see `Cursor/docs/DEPLOYMENT.md`)

3. **Update Frontend Backend URL**:
   - After backend deploys, update `NEXT_PUBLIC_API_BASE_URL` in Vercel

## Security Recommendations

⚠️ **IMPORTANT**: The Azure keys in old commits should be rotated:
1. Generate new keys in Azure Portal
2. Update environment variables in Render/Vercel
3. Old keys will remain in git history but should be disabled in Azure

See `Cursor/docs/DEPLOYMENT.md` for complete deployment instructions.

