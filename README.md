# GTM API Utilities - Reusable Tools

This folder contains reusable Google Tag Manager API tools that can be used across **any GTM container/project**.

## ✅ Credentials are Reusable!

**YES** - The OAuth 2.0 credentials can be used for **ANY GTM container** that your Google account has access to. The credentials authenticate **you**, not a specific container.

- ✅ Same credentials work for FDU, Arcadia, Cooper, or any other client
- ✅ Same credentials work across different Google accounts (if you have access)
- ✅ One-time setup, use everywhere

## Setup

1. **Place credentials file here**:
   - Copy your OAuth 2.0 credentials JSON file to this folder
   - Or create a symlink: `ln -s /path/to/credentials.json credentials.json`

2. **Install dependencies** (one time):
   ```bash
   python3 -m pip install --break-system-package \
     google-api-python-client \
     google-auth-httplib2 \
     google-auth-oauthlib
   ```

3. **Authenticate** (one time per machine):
   ```bash
   python3 gtm_api_tool.py --auth
   ```
   - This creates `gtm_token.json` (saved locally, not shared)

## Usage

### List Tags in a Container
```bash
python3 gtm_api_tool.py --list-tags \
  --account-id ACCOUNT_ID \
  --container-id CONTAINER_ID \
  --workspace-id WORKSPACE_ID
```

### Update Tags with Consent Settings
```bash
# Dry run first
python3 gtm_api_tool.py --update-consent \
  --account-id ACCOUNT_ID \
  --container-id CONTAINER_ID \
  --workspace-id WORKSPACE_ID \
  --dry-run

# Actual update
python3 gtm_api_tool.py --update-consent \
  --account-id ACCOUNT_ID \
  --container-id CONTAINER_ID \
  --workspace-id WORKSPACE_ID
```

### Get Container Info
```bash
python3 gtm_api_tool.py --container-info \
  --account-id ACCOUNT_ID \
  --container-id CONTAINER_ID
```

## Finding Container Information

### From GTM URL:
```
https://tagmanager.google.com/#/container/accounts/ACCOUNT_ID/containers/CONTAINER_ID/workspaces/WORKSPACE_ID
```

- **Account ID**: First number in URL
- **Container ID**: Second number in URL  
- **Workspace ID**: Last number in URL

### From GTM Interface:
1. Go to GTM → Admin
2. Account Settings → Account ID
3. Container Settings → Container ID
4. Workspaces → Click workspace → Workspace ID in URL

## Examples

### FDU Container (GTM-M4M6SDN)
```bash
python3 gtm_api_tool.py --list-tags \
  --account-id 6000400879 \
  --container-id 30434954 \
  --workspace-id 53
```

### Another Container
```bash
python3 gtm_api_tool.py --list-tags \
  --account-id 123456789 \
  --container-id 987654321 \
  --workspace-id 10
```

## Notes

- **Credentials are reusable**: Same credentials work for all containers
- **Token is local**: `gtm_token.json` is saved on your machine (not shared)
- **Permissions**: You need edit access to the container you're working with
- **Workspace vs Published**: Changes are made in workspace (draft), must publish manually

## Troubleshooting

### "Access denied"
- Verify your Google account has edit permissions on the container
- Check container permissions in GTM → Admin → User Management

### "Container not found"
- Double-check Account ID and Container ID
- Ensure you're using the correct Google account

### "Workspace not found"
- Get workspace ID from GTM URL when viewing the workspace
- Workspace IDs change when you create new workspaces

