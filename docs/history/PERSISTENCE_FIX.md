# Stable application identification

> This file used to describe identification by file name and size. That is outdated: see below and CHANGELOG.md.

## How an application is identified (current)

The identifier does not depend on the path, the version or the file size. The version, architecture and service words are stripped from the file name
(`Obsidian-1.5.3-x86_64.AppImage` → `obsidian`), and the identifier is `sha256("v2:" + name)[:16]` of the resulting name. Therefore:

- moving a file does not create a duplicate menu entry, and the settings are kept;
- updating to a new version keeps the settings, and the wrapper and the menu entry are updated automatically;
- copies of the same application in different folders are shown as one entry.

Old profiles (by name and size) are migrated automatically, the original file is kept as `*.migrated`,
and the application's private home folder moves to the new identifier.

Limitation: the identity is determined by the file name, not by the content — any file with the same name
without a version inherits the profile and the private data of that application.
