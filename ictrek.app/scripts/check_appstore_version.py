#!/usr/bin/env python3
"""Reject a release that could overwrite a published App Store version."""
import os
import sys
import urllib.request

from release_version import version_key


def check(record, version):
    if record.get('code') == 20207:
        return
    data = record.get('data')
    if record.get('code') != 0 or not isinstance(data, dict):
        raise ValueError('Cannot verify App Store versions')
    if data.get('id') != 'com.ictrek.v-note' or not isinstance(data.get('versions'), list):
        raise ValueError('Unexpected App Store response')
    proposed = version_key(version)
    existing = [version_key(item) for item in data['versions']]
    if existing and proposed <= max(existing):
        raise ValueError('Release version must exceed every App Store version')


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: check_appstore_version.py PACKAGE_VERSION')
    version_key(sys.argv[1])
    import yaml
    url = os.environ['VOS_APPSTORE_URL'].rstrip('/') + '/repository/apps-prod/index.yml'
    with urllib.request.urlopen(url, timeout=30) as response:
        apps = yaml.safe_load(response)['apps']
    if not isinstance(apps, list) or not apps:
        raise ValueError('Invalid App Store index')
    matches = [app for app in apps if app['id'] == 'com.ictrek.v-note']
    if len(matches) != 1 or not isinstance(matches[0]['releases'], list) or not matches[0]['releases']:
        raise ValueError('Cannot verify V-Note releases')
    versions = [release['version'] for release in matches[0]['releases']]
    check({'code': 0, 'data': {'id': matches[0]['id'], 'versions': versions}}, sys.argv[1])
    print('PASS: App Store version is available')


if __name__ == '__main__':
    main()
