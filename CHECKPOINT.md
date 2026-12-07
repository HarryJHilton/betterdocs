# Completed checkpoint: Image Comparison and repository line endings

## Essential Blocks Image Comparison

Implemented semantic authoring with:

```text
:::image-comparison
![[FOE/Building-Management/IMG_1632.webp]]
![[FOE/Building-Management/S0002.webp]]
:::
```

Validated production Pair 2:

- Left: `FOE/Building-Management/IMG_1632.webp`, attachment `52386`, iPad Upgrade mode.
- Right: `FOE/Building-Management/S0002.webp`, attachment `52385`, desktop Upgrade mode.
- Semantic source order determines left/right placement.

Implementation followed the intended test-first sequence:

1. Pair 2 integration test added using real manifest media.
2. **RED:** parser rejected `image-comparison`.
3. Parser vocabulary extended.
4. **RED:** renderer reported `Unsupported node kind: image-comparison`.
5. Dedicated `essential_image_comparison.py` renderer implemented.
6. Renderer wired into semantic dispatch.
7. **GREEN:** Pair 2 test passed.
8. Full regression suite passed **55/55**.

The renderer is based on the native Pair 1 Essential Blocks specimen, with the validated baseline:

- centre aligned;
- horizontal comparison;
- hover enabled;
- labels disabled;
- initial slider position 50;
- line width 4;
- handle disabled.

## WordPress validation

Pair 2 was rendered with real media and inserted immediately after the progression/Timeline and before the following content.

Hands-on validation established:

- correct visual placement;
- correct image overlay/comparison behaviour;
- hover response functions within the Image Comparison block;
- hover response stops when the pointer leaves the block;
- save/reload preserves the block and its behaviour.

The canonical Building Management Markdown was subsequently updated with the same `:::image-comparison` semantic block, followed by another **55/55** regression run.

## Media manifest

The validated server manifest was transferred to:

`tools/data/foe_media_manifest.json`

Local inspection established:

- **52 assets**;
- **52 unique canonical paths**;
- **52 key-to-`canonical_path` matches**;
- **49 populated alt texts**;
- **3 deliberately unassigned alt texts**.

The tests no longer encode a fixed media count. Manifest validation now checks structural invariants, allowing the media collection to grow without legitimate additions breaking the test suite.

The WordPress-side manifest exporter is now retained as source tooling at:

`tools/wordpress/export_foe_media_manifest.php`

## Documentation

`tools/README.md` now documents the Image Comparison authoring, rendering and validation pattern.

The root `README.md` was also repaired. Old unresolved merge-conflict markers were removed and the README now describes the consolidated BetterDocs repository and points to the converter documentation.

## Git improvements

Image Comparison was committed and pushed as:

```text
c2e9a54  Add Essential Blocks image comparison support
```

A stable PowerShell `git` command was also configured through the PowerShell profile. It dynamically selects the newest GitHub Desktop bundled Git rather than hard-coding the current `app-*` version.

## CRLF/LF policy

Investigation established:

- GitHub Desktop configuration has `core.autocrlf=true`;
- `core.eol` is not explicitly configured;
- the repository previously had no `.gitattributes`;
- the existing Git index was already consistently `i/lf`;
- Windows working copies contained a mixture of LF, CRLF and a few mixed files.

Therefore **no repository-wide renormalisation was performed**.

A repository-level `.gitattributes` now makes the policy explicit:

> Cross-platform BetterDocs source and documentation are canonical LF text. Windows command files use CRLF.

Explicit LF rules cover Markdown, Python, PHP, JSON, YAML, CSS, JavaScript, HTML, SQL, text files, TOML and the repository control files `.gitattributes` and `.gitignore`.

Representative files were verified with `git check-attr` as:

```text
text: set
eol: lf
```

The policy was committed in two deliberately separate checkpoints:

```text
96f4295  Define repository line-ending policy
b5472f5  Refine line-ending policy for repository control files
```

The final GitHub review confirmed that `b5472f5` contains only the intended policy refinement.

## Final repository state

The final history is:

```text
b5472f5  Refine line-ending policy for repository control files
96f4295  Define repository line-ending policy
c2e9a54  Add Essential Blocks image comparison support
f2509c2  Complete Essential Blocks filterable gallery renderer
a0ede62  Wire media manifest into converter CLI
3af3887  Implement Essential Blocks filterable gallery
279e0d8  Add Essential Blocks Slider rendering
dc69bfa  Add media resolver and start EB Slider support
```

`HEAD`, local `main`, `origin/main` and `origin/HEAD` were aligned at `b5472f5`, and the final:

```powershell
git status --short
```

returned **no output**.

**Checkpoint complete: Image Comparison is implemented, documented, regression-tested, WordPress-validated and pushed; the media-manifest tests are growth-safe; and BetterDocs now has an explicit, evidence-based LF/CRLF policy.**
