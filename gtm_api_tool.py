#!/usr/bin/env python3
"""
Reusable Google Tag Manager API Tool

This tool can be used with ANY GTM container that your Google account has access to.
The OAuth credentials authenticate YOU, not a specific container.

Usage:
    # First time: Authenticate
    python3 gtm_api_tool.py --auth

    # List tags in any container
    python3 gtm_api_tool.py --list-tags \
      --account-id ACCOUNT_ID \
      --container-id CONTAINER_ID \
      --workspace-id WORKSPACE_ID

    # List triggers in any container
    python3 gtm_api_tool.py --list-triggers \
      --account-id ACCOUNT_ID \
      --container-id CONTAINER_ID \
      --workspace-id WORKSPACE_ID

    # List variables in any container
    python3 gtm_api_tool.py --list-variables \
      --account-id ACCOUNT_ID \
      --container-id CONTAINER_ID \
      --workspace-id WORKSPACE_ID

    # Update tags with consent settings
    python3 gtm_api_tool.py --update-consent \
      --account-id ACCOUNT_ID \
      --container-id CONTAINER_ID \
      --workspace-id WORKSPACE_ID \
      --dry-run
"""

import json
import os
import sys
import argparse
from typing import Dict, List, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# GTM API scopes
SCOPES = ['https://www.googleapis.com/auth/tagmanager.edit.containers']

# Get the script directory and find shared credentials folder
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SHARED_CREDENTIALS = os.path.join(SCRIPT_DIR, 'credentials.json')
TOKEN_FILE = os.path.join(SCRIPT_DIR, 'gtm_token.json')


def find_credentials_file() -> Optional[str]:
    """Find credentials file in multiple possible locations."""
    # Try shared location first
    if os.path.exists(SHARED_CREDENTIALS):
        return SHARED_CREDENTIALS
    
    # Try current directory
    local_creds = 'credentials.json'
    if os.path.exists(local_creds):
        return local_creds
    
    # Try common locations
    possible_locations = [
        os.path.join(os.path.expanduser('~'), '.gtm-api', 'credentials.json'),
        os.path.join(os.getcwd(), 'attachments', 'client_secret_*.json'),
    ]
    
    for location in possible_locations:
        if '*' in location:
            # Handle glob patterns
            import glob
            matches = glob.glob(location)
            if matches:
                return matches[0]
        elif os.path.exists(location):
            return location
    
    return None


def authenticate() -> Credentials:
    """Authenticate and return credentials."""
    creds = None
    
    # Load existing token
    if os.path.exists(TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        except Exception as e:
            print(f"Warning: Could not load existing token: {e}")
    
    # Refresh or get new token
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None
        
        if not creds:
            credential_file = find_credentials_file()
            if not credential_file:
                raise FileNotFoundError(
                    f"Credentials file not found.\n"
                    f"Please place your OAuth 2.0 credentials JSON file at:\n"
                    f"  - {SHARED_CREDENTIALS}\n"
                    f"  - Or in current directory as 'credentials.json'\n"
                    f"\nDownload from: https://console.cloud.google.com/apis/credentials"
                )
            
            print(f"Using credentials file: {credential_file}")
            flow = InstalledAppFlow.from_client_secrets_file(credential_file, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save token for future use
        try:
            with open(TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        except Exception as e:
            print(f"Warning: Could not save token to {TOKEN_FILE}: {e}")
            # Try saving to current directory as fallback
            local_token = 'gtm_token.json'
            with open(local_token, 'w') as token:
                token.write(creds.to_json())
            print(f"Token saved to: {local_token}")
    
    return creds


def get_service(creds: Credentials):
    """Get GTM API service."""
    return build('tagmanager', 'v2', credentials=creds)


def list_tags(service, account_id: str, container_id: str, workspace_id: str):
    """List all tags in a workspace."""
    try:
        tags = service.accounts().containers().workspaces().tags().list(
            parent=f'accounts/{account_id}/containers/{container_id}/workspaces/{workspace_id}'
        ).execute()
        
        tag_list = tags.get('tag', [])
        print(f"\nFound {len(tag_list)} tags:")
        for tag in tag_list:
            consent = tag.get('consentSettings', {})
            status = consent.get('consentStatus', 'NOT_SET')
            print(f"  - {tag['name']} (ID: {tag['tagId']}, Type: {tag['type']}, Consent: {status})")
            if consent:
                print(f"    Full Consent Settings: {consent}")
        
        return tag_list
    except HttpError as error:
        print(f"Error: {error}")
        if hasattr(error, 'content'):
            try:
                error_details = json.loads(error.content.decode())
                print(f"Details: {error_details}")
            except:
                pass
        return []


def list_triggers(service, account_id: str, container_id: str, workspace_id: str):
    """List all triggers in a workspace."""
    try:
        triggers = service.accounts().containers().workspaces().triggers().list(
            parent=f'accounts/{account_id}/containers/{container_id}/workspaces/{workspace_id}'
        ).execute()
        
        trigger_list = triggers.get('trigger', [])
        print(f"\nFound {len(trigger_list)} triggers:")
        for trigger in trigger_list:
            trigger_type = trigger.get('type', 'N/A')
            print(f"  - {trigger['name']} (ID: {trigger['triggerId']}, Type: {trigger_type})")
            # Show filter if present
            if trigger.get('filter'):
                print(f"    Filter: {json.dumps(trigger.get('filter'), indent=6)}")
        
        return trigger_list
    except HttpError as error:
        print(f"Error: {error}")
        if hasattr(error, 'content'):
            try:
                error_details = json.loads(error.content.decode())
                print(f"Details: {error_details}")
            except:
                pass
        return []


def list_variables(service, account_id: str, container_id: str, workspace_id: str):
    """List all variables in a workspace."""
    try:
        variables = service.accounts().containers().workspaces().variables().list(
            parent=f'accounts/{account_id}/containers/{container_id}/workspaces/{workspace_id}'
        ).execute()
        
        variable_list = variables.get('variable', [])
        print(f"\nFound {len(variable_list)} variables:")
        for variable in variable_list:
            variable_type = variable.get('type', 'N/A')
            format_value = variable.get('formatValue', {})
            print(f"  - {variable['name']} (ID: {variable['variableId']}, Type: {variable_type})")
            # Show format value if present
            if format_value:
                print(f"    Format Value: {json.dumps(format_value, indent=6)}")
        
        return variable_list
    except HttpError as error:
        print(f"Error: {error}")
        if hasattr(error, 'content'):
            try:
                error_details = json.loads(error.content.decode())
                print(f"Details: {error_details}")
            except:
                pass
        return []


def list_workspaces(service, account_id: str, container_id: str):
    """List all workspaces in a container."""
    try:
        workspaces = service.accounts().containers().workspaces().list(
            parent=f'accounts/{account_id}/containers/{container_id}'
        ).execute()
        
        workspace_list = workspaces.get('workspace', [])
        print(f"\nFound {len(workspace_list)} workspaces:")
        for ws in workspace_list:
            print(f"  - {ws['name']} (ID: {ws['workspaceId']})")
        
        return workspace_list
    except HttpError as error:
        print(f"Error: {error}")
        return []


def list_accounts(service):
    """List all GTM accounts the authenticated user has access to."""
    try:
        result = service.accounts().list().execute()
        accounts = result.get('account', [])
        print(f"\nFound {len(accounts)} account(s):")
        for acc in accounts:
            print(f"  Account ID: {acc.get('accountId')}  Name: {acc.get('name', 'N/A')}")
        return accounts
    except HttpError as error:
        print(f"Error: {error}")
        return []


def list_containers(service, account_id: str):
    """List all containers in an account."""
    try:
        result = service.accounts().containers().list(
            parent=f'accounts/{account_id}'
        ).execute()
        containers = result.get('container', [])
        print(f"\nAccount {account_id} - Found {len(containers)} container(s):")
        for c in containers:
            print(f"  Public ID: {c.get('publicId', 'N/A')}  |  Name: {c.get('name', 'N/A')}  |  Container ID: {c.get('containerId')}")
        return containers
    except HttpError as error:
        print(f"Error: {error}")
        return []


def get_container_info(service, account_id: str, container_id: str):
    """Get container information."""
    try:
        container = service.accounts().containers().get(
            path=f'accounts/{account_id}/containers/{container_id}'
        ).execute()
        
        print(f"\nContainer Information:")
        print(f"  Name: {container.get('name', 'N/A')}")
        print(f"  Public ID: {container.get('publicId', 'N/A')}")
        print(f"  Account ID: {container.get('accountId', 'N/A')}")
        print(f"  Container ID: {container.get('containerId', 'N/A')}")
        print(f"  Usage Context: {', '.join(container.get('usageContext', []))}")
        
        return container
    except HttpError as error:
        print(f"Error: {error}")
        return None


def determine_tag_consent(tag: Dict[str, Any]) -> Dict[str, str]:
    """Determine consent settings for a tag."""
    tag_type = tag.get('type', '').lower()
    tag_name = tag.get('name', '').lower()
    
    # Default: denied for all
    consent = {
        'ad_storage': 'denied',
        'analytics_storage': 'denied',
        'functionality_storage': 'granted',
        'personalization_storage': 'denied',
        'security_storage': 'granted',
    }
    
    # Analytics tags
    if tag_type in ['ua', 'gaawe', 'googtag'] or 'ga' in tag_name or 'analytics' in tag_name:
        consent['analytics_storage'] = 'granted'
        if 'ads' in tag_name or 'advertising' in tag_name:
            consent['ad_storage'] = 'granted'
    
    # Google Ads
    if tag_type == 'awct' or 'google ads' in tag_name or 'gads' in tag_name:
        consent['ad_storage'] = 'granted'
        consent['analytics_storage'] = 'granted'
    
    # Floodlights
    if tag_type == 'flc' or 'floodlight' in tag_name:
        consent['ad_storage'] = 'granted'
        consent['analytics_storage'] = 'granted'
    
    # Marketing pixels
    marketing_keywords = ['meta', 'facebook', 'linkedin', 'tiktok', 'niche', 'sextant', 'cybba', 'remarketing']
    if any(keyword in tag_name for keyword in marketing_keywords):
        consent['ad_storage'] = 'granted'
        consent['analytics_storage'] = 'granted'
    
    # Microsoft Clarity
    if 'clarity' in tag_name:
        consent['analytics_storage'] = 'granted'
    
    return consent


def update_tag_consent(
    service,
    account_id: str,
    container_id: str,
    workspace_id: str,
    tag: Dict[str, Any],
    dry_run: bool = False
) -> bool:
    """Update a tag with consent settings."""
    tag_id = tag['tagId']
    tag_name = tag['name']
    
    # Determine consent needs
    consent_needs = determine_tag_consent(tag)
    
    # Build consent settings for GTM API
    # API expects 'NEEDED' or 'NOT_NEEDED' for consentStatus
    # and a consentType object specifying which consents are needed
    
    needed_consents = [
        k for k, v in consent_needs.items()
        if v == 'granted' and k in ['ad_storage', 'analytics_storage']
    ]
    
    if needed_consents:
        # Build consentType as a Parameter LIST structure
        # Validated structure from GTM API output:
        # {'consentStatus': 'needed', 'consentType': {'type': 'list', 'list': [{'type': 'template', 'value': 'analytics_storage'}, ...]}}
        consent_type_list = [
            {'type': 'template', 'value': consent}
            for consent in needed_consents
        ]
        consent_settings = {
            'consentStatus': 'needed',
            'consentType': {
                'type': 'list',
                'list': consent_type_list
            }
        }
    else:
        consent_settings = {
            'consentStatus': 'notNeeded'
        }
    
    # Update tag
    tag['consentSettings'] = consent_settings
    
    if dry_run:
        print(f"[DRY RUN] Would update: {tag_name} (ID: {tag_id})")
        print(f"  Consent: {consent_settings}")
        return True
    
    try:
        tag_path = f'accounts/{account_id}/containers/{container_id}/workspaces/{workspace_id}/tags/{tag_id}'
        updated_tag = service.accounts().containers().workspaces().tags().update(
            path=tag_path,
            body=tag
        ).execute()
        
        print(f"✓ Updated: {tag_name} (ID: {tag_id})")
        return True
    except HttpError as error:
        print(f"✗ Error updating {tag_name}: {error}")
        return False


def setup_popup_view(
    service,
    account_id: str,
    container_id: str,
    workspace_id: str,
    dry_run: bool = False
) -> bool:
    """
    Create GTM variable (DLV - popup_id), trigger (CE - popup_view), and GA4 event tag
    for ACCWM-58 popup tracking. Uses existing {{GA4 - Measurement ID}} variable.
    """
    parent = f'accounts/{account_id}/containers/{container_id}/workspaces/{workspace_id}'
    try:
        # 1. Create Data Layer Variable: popup_id
        var_body = {
            'name': 'DLV - popup_id',
            'type': 'v',
            'parameter': [
                {'type': 'integer', 'key': 'dataLayerVersion', 'value': '2'},
                {'type': 'boolean', 'key': 'setDefaultValue', 'value': 'false'},
                {'type': 'template', 'key': 'name', 'value': 'popup_id'}
            ]
        }
        if dry_run:
            print(f"[DRY RUN] Would create variable: {var_body['name']}")
        else:
            var_res = service.accounts().containers().workspaces().variables().create(
                parent=parent, body=var_body
            ).execute()
            print(f"✓ Created variable: {var_res.get('name')} (ID: {var_res.get('variableId')})")

        # 2. Create Custom Event trigger: popup_view
        trigger_body = {
            'name': 'CE - popup_view',
            'type': 'customEvent',
            'customEventFilter': [
                {
                    'type': 'equals',
                    'parameter': [
                        {'type': 'template', 'key': 'arg0', 'value': '{{_event}}'},
                        {'type': 'template', 'key': 'arg1', 'value': 'popup_view'}
                    ]
                }
            ]
        }
        if dry_run:
            print(f"[DRY RUN] Would create trigger: {trigger_body['name']}")
            trigger_id = 'NEW'
        else:
            trigger_res = service.accounts().containers().workspaces().triggers().create(
                parent=parent, body=trigger_body
            ).execute()
            trigger_id = trigger_res.get('triggerId')
            print(f"✓ Created trigger: {trigger_res.get('name')} (ID: {trigger_id})")

        # 3. Create GA4 event tag: popup_view with popup_id parameter
        tag_body = {
            'name': 'GA4 - Event - Popup View',
            'type': 'gaawe',
            'parameter': [
                {'type': 'boolean', 'key': 'sendEcommerceData', 'value': 'false'},
                {
                    'type': 'list',
                    'key': 'eventSettingsTable',
                    'list': [
                        {
                            'type': 'map',
                            'map': [
                                {'type': 'template', 'key': 'parameter', 'value': 'popup_id'},
                                {'type': 'template', 'key': 'parameterValue', 'value': '{{DLV - popup_id}}'}
                            ]
                        }
                    ]
                },
                {'type': 'boolean', 'key': 'enhancedUserId', 'value': 'false'},
                {'type': 'template', 'key': 'eventName', 'value': 'popup_view'},
                {'type': 'template', 'key': 'measurementIdOverride', 'value': '{{GA4 - Measurement ID}}'}
            ],
            'firingTriggerId': [trigger_id] if not dry_run else [],
            'tagFiringOption': 'oncePerLoad'
        }
        if dry_run:
            print(f"[DRY RUN] Would create tag: {tag_body['name']} (firing on trigger ID {trigger_id})")
        else:
            tag_res = service.accounts().containers().workspaces().tags().create(
                parent=parent, body=tag_body
            ).execute()
            print(f"✓ Created tag: {tag_res.get('name')} (ID: {tag_res.get('tagId')})")

        print("\n✓ Popup view setup complete. Create a version and publish in GTM to go live.")
        return True
    except HttpError as error:
        print(f"Error: {error}")
        if hasattr(error, 'content') and error.content:
            try:
                print(json.dumps(json.loads(error.content.decode()), indent=2))
            except Exception:
                pass
        return False


def update_all_tags_consent(
    service,
    account_id: str,
    container_id: str,
    workspace_id: str,
    dry_run: bool = False
):
    """Update all tags in a workspace with consent settings."""
    tags = list_tags(service, account_id, container_id, workspace_id)
    
    if not tags:
        print("No tags found.")
        return
    
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Updating {len(tags)} tags...")
    
    updated = 0
    failed = 0
    skipped = 0
    
    for tag in tags:
        # Check if already has consent settings
        consent = tag.get('consentSettings', {})
        consent_status = consent.get('consentStatus', '').upper()
        # API returns 'notSet' (lowercase) or 'NOT_SET' (uppercase)
        if consent_status not in ['NOT_SET', 'NOTSET', '']:
            skipped += 1
            continue
        
        if update_tag_consent(service, account_id, container_id, workspace_id, tag, dry_run):
            updated += 1
        else:
            failed += 1
    
    print(f"\n{'[DRY RUN] ' if dry_run else ''}Summary:")
    print(f"  Updated: {updated}")
    print(f"  Failed: {failed}")
    print(f"  Skipped: {skipped}")


def main():
    parser = argparse.ArgumentParser(
        description='Reusable Google Tag Manager API Tool - Works with any container',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Authenticate (first time)
  python3 gtm_api_tool.py --auth

  # List workspaces in a container
  python3 gtm_api_tool.py --list-workspaces --account-id 123 --container-id 456

  # List tags in a workspace
  python3 gtm_api_tool.py --list-tags --account-id 123 --container-id 456 --workspace-id 789

  # List triggers in a workspace
  python3 gtm_api_tool.py --list-triggers --account-id 123 --container-id 456 --workspace-id 789

  # List variables in a workspace
  python3 gtm_api_tool.py --list-variables --account-id 123 --container-id 456 --workspace-id 789

  # Update tags with consent (dry run)
  python3 gtm_api_tool.py --update-consent --account-id 123 --container-id 456 --workspace-id 789 --dry-run

  # Update tags with consent (actual)
  python3 gtm_api_tool.py --update-consent --account-id 123 --container-id 456 --workspace-id 789
        """
    )
    
    parser.add_argument('--auth', action='store_true', help='Authenticate and save credentials')
    parser.add_argument('--list-accounts', action='store_true', help='List all GTM accounts')
    parser.add_argument('--list-containers', action='store_true', help='List containers in an account (use with --account-id)')
    parser.add_argument('--list-workspaces', action='store_true', help='List workspaces in container')
    parser.add_argument('--list-tags', action='store_true', help='List all tags in workspace')
    parser.add_argument('--list-triggers', action='store_true', help='List all triggers in workspace')
    parser.add_argument('--list-variables', action='store_true', help='List all variables in workspace')
    parser.add_argument('--container-info', action='store_true', help='Get container information')
    parser.add_argument('--update-consent', action='store_true', help='Update tags with consent settings')
    parser.add_argument('--setup-popup-view', action='store_true', help='Create DLV popup_id, CE popup_view, GA4 event tag (ACCWM-58)')
    parser.add_argument('--dry-run', action='store_true', help='Dry run (no actual updates)')
    parser.add_argument('--account-id', help='GTM Account ID (required for most operations)')
    parser.add_argument('--container-id', help='GTM Container ID (required for most operations)')
    parser.add_argument('--workspace-id', help='GTM Workspace ID (required for tag operations)')
    
    args = parser.parse_args()
    
    if args.auth:
        print("Authenticating...")
        try:
            creds = authenticate()
            print(f"✓ Authentication successful! Token saved to {TOKEN_FILE}")
        except Exception as e:
            print(f"✗ Authentication failed: {e}")
            sys.exit(1)
        return
    
    # Authenticate for other operations
    try:
        creds = authenticate()
        service = get_service(creds)
    except Exception as e:
        print(f"Authentication error: {e}")
        print("Run with --auth first to authenticate")
        sys.exit(1)
    
    if args.list_accounts:
        list_accounts(service)
    
    if args.list_containers:
        if not args.account_id:
            print("Error: --account-id required")
            sys.exit(1)
        list_containers(service, args.account_id)
    
    if args.container_info:
        if not args.account_id or not args.container_id:
            print("Error: --account-id and --container-id required")
            sys.exit(1)
        get_container_info(service, args.account_id, args.container_id)
    
    if args.list_workspaces:
        if not args.account_id or not args.container_id:
            print("Error: --account-id and --container-id required")
            sys.exit(1)
        list_workspaces(service, args.account_id, args.container_id)
    
    if args.list_tags:
        if not args.account_id or not args.container_id or not args.workspace_id:
            print("Error: --account-id, --container-id, and --workspace-id required")
            sys.exit(1)
        list_tags(service, args.account_id, args.container_id, args.workspace_id)
    
    if args.list_triggers:
        if not args.account_id or not args.container_id or not args.workspace_id:
            print("Error: --account-id, --container-id, and --workspace-id required")
            sys.exit(1)
        list_triggers(service, args.account_id, args.container_id, args.workspace_id)
    
    if args.list_variables:
        if not args.account_id or not args.container_id or not args.workspace_id:
            print("Error: --account-id, --container-id, and --workspace-id required")
            sys.exit(1)
        list_variables(service, args.account_id, args.container_id, args.workspace_id)
    
    if args.setup_popup_view:
        if not args.account_id or not args.container_id or not args.workspace_id:
            print("Error: --account-id, --container-id, and --workspace-id required")
            sys.exit(1)
        if args.dry_run:
            print("DRY RUN MODE - No changes will be made\n")
        setup_popup_view(
            service,
            args.account_id,
            args.container_id,
            args.workspace_id,
            dry_run=args.dry_run
        )
    
    if args.update_consent:
        if not args.account_id or not args.container_id or not args.workspace_id:
            print("Error: --account-id, --container-id, and --workspace-id required")
            sys.exit(1)
        
        if args.dry_run:
            print("DRY RUN MODE - No changes will be made\n")
        
        update_all_tags_consent(
            service,
            args.account_id,
            args.container_id,
            args.workspace_id,
            dry_run=args.dry_run
        )
    
    if not any([args.auth, args.list_accounts, args.list_containers, args.container_info, args.list_workspaces, args.list_tags, args.list_triggers, args.list_variables, args.setup_popup_view, args.update_consent]):
        parser.print_help()


if __name__ == '__main__':
    main()

