# BetterDocs Git Import Existing-Document Bug

## Status

Reported to WPDeveloper on 8 December 2026. WPDeveloper acknowledged the report and is investigating.

This folder preserves the reproduction evidence and investigation state so follow-up questions can be answered without reconstructing the test.

## Environment

- Site: harryhilton.com
- Repository: HarryJHilton/betterdocs
- Branch: main
- BetterDocs Git docs directory: `content/`
- BetterDocs: 4.9.8
- BetterDocs Pro: 4.4.1
- PHP: 8.2.36
- PHP handler: `plesk-php82-fpm`

## Publishing architecture

`betterdocs/authored/...` → converter → `content/...` → BetterDocs Git Sync

Building Management paths:

- Canonical source: `betterdocs/authored/forge-of-empires/building-management/building-management-guide.md`
- Generated import: `content/building-management-guide.md`

## Converter verification

A UTF-8 BOM introduced during a PowerShell recovery caused the source H1 to be parsed as a paragraph.

A regression test was added and the converter now removes a leading U+FEFF before Markdown rendering.

Verified after the fix:

- generated output begins with a genuine Gutenberg H1;
- both Essential Blocks Image Comparison blocks are present;
- full converter suite: **56 tests passed**;
- fix committed as `76591a5` (`Handle UTF-8 BOM in Markdown headings`).

## Reproduction

The defect was reproduced in two independent cases:

### Original document

- Post ID: `52223`
- Slug: `building-management-guide`

BetterDocs associated the current Git file with the document, but direct WP-CLI inspection showed `post_content` still contained the old body, including the previous Essential Blocks Infobox and `PC/browser verification is pending`.

### Clean control document

The original post was moved to the Bin, not permanently deleted.

A new blank document was created and published with:

- Post ID: `52417`
- Title: `import test`
- Slug: `building-management-guide`
- Status: `publish`

`content/building-management-guide.md` was then selected through **Import MD Files → Import Selected**.

BetterDocs recorded the Git path and `synced` state, but the document received zero imported body content.

This independently reproduces the defect without the original document's revisions, autosaves, previous blocks or existing body.

## BetterDocs implementation inspected

PHP:

`betterdocs-pro/includes/Core/GitIntegration.php`

AJAX action:

`betterdocs_github_import_md`

Handler:

`ajax_import_md()`

The existing-document branch passes both `post_content` and `post_title` to `wp_update_post()` and records Git Sync metadata following a truthy, non-error update result.

`convert_from_markdown()` was also inspected. Generated Gutenberg content is substantially returned as-is.

JavaScript:

`betterdocs-pro/assets/build/admin/js/git-sync-modal.js`

The **Import Selected** handler:

- recognises an existing document;
- presents the overwrite confirmation;
- invokes the import mutation after confirmation;
- posts `betterdocs_github_import_md` through WordPress `admin-ajax.php`.

No obvious selection or request-construction defect was found in the inspected bundle.

## Current finding

A clean existing BetterDocs document can be associated with the correct repository path and recorded as synced while its body remains unpopulated.

The precise internal cause has been reported to WPDeveloper for investigation.

## Evidence

The public evidence image is a composite with the unnecessary server identifier redacted. Original ShareX screenshots remain outside the repository.

The support-facing report is preserved separately in `bug-report.md`.

## Preservation state

- Original post `52223` remains in the Bin.
- Control post `52417` remains available as the clean reproduction.
- Temporary PHP diagnostic logging was removed.
- The original BetterDocs Pro PHP file was restored.
- PHP 8.2 FPM was restarted successfully after restoration.
- Public-repository diligence found no credential/secret matches in the material checked.

Blocks 6.5.5 remains deliberately parked because its release notes mention an Image Comparison fix. Image Comparison is used by the rebuilt guide, but that pending update is separate from the BetterDocs Git Import defect documented here.