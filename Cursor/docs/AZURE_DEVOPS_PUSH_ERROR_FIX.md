# Azure DevOps Push Error Fix Guide

## 🔍 Error Analysis

**Error Message:**
```
TF401019: The Git repository with name or identifier TechTribe does not exist 
or you do not have permissions for the operation you are attempting.
```

**What This Means:**
- The repository URL might be incorrect
- You might not have write permissions
- The repository name might be different
- Your PAT might not have the right scopes

## ✅ Step-by-Step Fix

### Step 1: Find the Correct Repository Name

1. **Go to Azure DevOps:**
   ```
   https://dev.azure.com/evoketechnologies/TechTribe
   ```

2. **Navigate to Repos:**
   - Click on **"Repos"** in the left sidebar
   - Or go directly to: `https://dev.azure.com/evoketechnologies/TechTribe/_git`

3. **Check Repository List:**
   - You'll see all repositories in the project
   - Note the **exact name** of your repository
   - It might be different from "TechTribe"

4. **Get Clone URL:**
   - Click on the repository
   - Click **"Clone"** button
   - Copy the HTTPS URL
   - It should look like: `https://dev.azure.com/evoketechnologies/TechTribe/_git/[REPO_NAME]`

### Step 2: Update Remote URL

Once you have the correct repository name, update your remote:

```powershell
# Replace [REPO_NAME] with the actual repository name
git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/[REPO_NAME]
```

**Example:**
```powershell
# If repository is actually named "vendor-onboarding"
git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/vendor-onboarding
```

### Step 3: Verify Repository Access

Test if you can access the repository:

```powershell
# Test read access
git ls-remote origin

# If this works, you should see branch references
```

### Step 4: Check Your Permissions

1. **Go to Project Settings:**
   ```
   https://dev.azure.com/evoketechnologies/TechTribe/_settings/repositories
   ```

2. **Check Repository Permissions:**
   - Find your repository
   - Click on it
   - Go to **"Security"** tab
   - Verify you have **"Contribute"** or **"Administrator"** permissions

3. **If You Don't Have Permissions:**
   - Contact your project administrator
   - Request "Contribute" or "Administrator" access to the repository

### Step 5: Verify PAT Permissions

1. **Go to PAT Settings:**
   ```
   https://dev.azure.com/evoketechnologies/_usersSettings/tokens
   ```

2. **Check Your PAT:**
   - Verify it has **"Code (Read & Write)"** scope
   - Check expiration date
   - If expired or wrong scope, create a new PAT

3. **Create New PAT (if needed):**
   - Click **"+ New Token"**
   - Name: `Azure DevOps Push`
   - Organization: `evoketechnologies`
   - Scopes: **Code (Read & Write)**
   - Click **Create** and copy the token

### Step 6: Try Push Again

After fixing the remote URL and verifying permissions:

```powershell
# Push your branch
git push -u origin updated-dev
```

## 🔄 Alternative Solutions

### Option 1: Create Repository First

If the repository doesn't exist, create it:

1. Go to: `https://dev.azure.com/evoketechnologies/TechTribe/_git`
2. Click **"+ New repository"**
3. Name: `TechTribe` (or your preferred name)
4. Click **Create**
5. Then update your remote URL and push

### Option 2: Use Different Project/Organization

If you're in the wrong organization/project:

1. Check your organization: `https://dev.azure.com/[YOUR_ORG]`
2. Check your project: `https://dev.azure.com/[YOUR_ORG]/[YOUR_PROJECT]`
3. Update remote URL accordingly

### Option 3: Use SSH (if configured)

If SSH is set up:

```powershell
# Update remote to use SSH
git remote set-url origin git@ssh.dev.azure.com:v3/evoketechnologies/TechTribe/[REPO_NAME]

# Then push
git push -u origin updated-dev
```

## 🧪 Diagnostic Commands

Run these to diagnose the issue:

```powershell
# 1. Check current remote
git remote -v

# 2. Test repository access
git ls-remote origin

# 3. Try fetching (read-only test)
git fetch origin

# 4. List remote branches
git ls-remote --heads origin

# 5. Push with verbose output (see detailed errors)
git push -u origin updated-dev --verbose
```

## 📋 Checklist

Before pushing, verify:

- [ ] Repository exists in Azure DevOps
- [ ] You have the correct repository name
- [ ] Remote URL is correct
- [ ] You have "Contribute" or "Administrator" permissions
- [ ] PAT has "Code (Read & Write)" scope
- [ ] PAT hasn't expired
- [ ] You're using PAT as password (not regular password)

## 🆘 Still Having Issues?

1. **Check Azure DevOps Activity Log:**
   - Go to: `https://dev.azure.com/evoketechnologies/_usersSettings/audit`

2. **Contact Project Administrator:**
   - Ask them to verify repository name
   - Request repository access
   - Verify project/organization name

3. **Try Creating Repository Manually:**
   - Create repository in Azure DevOps first
   - Then push to it

## ✅ Quick Fix Script

Run the troubleshooting script:

```powershell
.\scripts\fix-azure-devops-push.ps1
```

This will help identify the exact issue.

