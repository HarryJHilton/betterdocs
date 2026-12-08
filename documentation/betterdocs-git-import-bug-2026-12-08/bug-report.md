### BetterDocs Pro Git Sync: existing document marked synced but body not imported

## Summary

BetterDocs Pro Git Sync can mark an existing BetterDocs document as synced with a repository file without writing that file's body into `post_content`.

The failure has been reproduced on both the original Building Management document and a newly created blank control document.

## Environment

- Site: harryhilton.com
- BetterDocs: 4.9.8
- BetterDocs Pro: 4.4.1
- PHP: 8.2.36
- Git provider: GitHub
- Repository: `HarryJHilton/betterdocs`
- Branch: `main`
- Configured docs directory: `content/`

## Repository file

`content/building-management-guide.md`

The repository file contains generated Gutenberg/BetterDocs block markup and was independently verified before import.

The converter test suite passed **56 tests**. The generated output includes a genuine Gutenberg H1 and the expected Essential Blocks Image Comparison blocks.

## Clean reproduction

1. Move the original Building Management document to the Bin without permanently deleting it.
2. Create a new blank BetterDocs document.
3. Publish the new document with slug `building-management-guide`.
4. Open BetterDocs Git Sync → Import MD Files.
5. Select `building-management-guide.md`.
6. Choose Import Selected and confirm overwrite.

Control document:

- ID: `52417`
- Title: `import test`
- Slug: `building-management-guide`
- Status: `publish`
- Modified: `2026-12-08 15:20:48`

## Expected result

The existing BetterDocs document's `post_content` should be populated with the contents fetched from:

`content/building-management-guide.md`

## Actual result

The clean control document received **zero imported body content**.

BetterDocs nevertheless associated the document with the Git file and recorded it as synced.

Captured metadata included:

_betterdocs_git_file_path: content/building-management-guide.md

_betterdocs_git_sync_status: synced

_betterdocs_git_last_sync: 2026-12-08 15:20:20

The diagnostic body-signature check returned no expected old or rebuilt content signatures. The stored-body pipeline showed effectively empty `post_content`.

This clean reproduction removes the original post's revisions, autosaves, existing Essential Blocks and previous body content as explanations.

## Original document reproduction

The original document, post ID `52223`, showed the same core failure in a different form.

BetterDocs updated Git Sync state and the document title, while direct WP-CLI inspection showed that the old `post_content` remained in the database.

The old body still contained:

- the previous Essential Blocks Infobox;
- `PC/browser verification is pending`.

The rebuilt Git file instead contains updated desktop/browser evidence and Essential Blocks Image Comparison blocks.

## Relevant installed implementation

The existing-document branch in:

`betterdocs-pro/includes/Core/GitIntegration.php`

uses:

$post_data = [

'ID' => $existing[0]->ID,

'post_content' => $html,

'post_title' => $title,

];

$post_id = wp_update_post( $post_data );

Git path, sync status, last-sync time and SHA metadata are subsequently recorded when `wp_update_post()` returns a truthy non-error result.

The installed `convert_from_markdown()` implementation was also inspected. For generated Gutenberg content it substantially returns the repository content as-is rather than converting it into another representation.

## JavaScript path inspected

Loaded bundle:

`betterdocs-pro/assets/build/admin/js/git-sync-modal.js`

The Import Selected control:

- recognises an existing document;
- presents the overwrite confirmation;
- invokes the import mutation after confirmation;
- sends `action=betterdocs_github_import_md`;
- includes the import nonce and JSON-encoded selected-file array;
- posts to WordPress `admin-ajax.php`.

No obvious file-selection or request-construction defect was found in the inspected bundle.

## Requested investigation

Please investigate:

1. Why an existing document can be marked synced while its `post_content` is not populated from the selected repository file.
2. Whether `ajax_import_md()` should verify the stored `post_content` after `wp_update_post()` before recording successful Git Sync metadata.
3. Whether any BetterDocs post-save or content processing can preserve, restore or discard the previous body during an existing-document import.
4. Why the same failure reproduces on a newly created blank document.

## Evidence

See:

`evidence/betterdocs-git-import-evidence.png`

The composite screenshot contains the clean control-post details, BetterDocs Git metadata and direct WP-CLI body diagnostics.

The public evidence image has the unnecessary server identifier redacted. Original screenshots remain outside the public repository.