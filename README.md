# EmbedHarbor Homebrew tap

Install [ehbom](https://github.com/EmbedHarbor/ehbom) on macOS or Linux for Arm64 or x86-64.

```sh
brew install embedharbor/tap/ehbom
ehbom version
brew test embedharbor/tap/ehbom
```

Read the [walkthrough](https://github.com/EmbedHarbor/ehbom/blob/main/docs/walkthrough.md) and [repair facts reference](https://github.com/EmbedHarbor/ehbom/blob/main/internal/repair/README.md) online.

The test uses a bundled synthetic SBOM. It checks validation, batch repair, reassessment and undo, including exact restoration of the original bytes.

To update an existing installation, run `brew update` followed by `brew upgrade embedharbor/tap/ehbom`.

Homebrew checks the downloaded tarball against the SHA-256 digest pinned in the formula. For independent Sigstore verification, see the [verification instructions](https://github.com/EmbedHarbor/ehbom/blob/main/docs/releasing.md). The formula makes no claim of native OS code signing.

## Updating the formula

Verify the upstream release manifest with Sigstore following the release instructions. Place the four tarballs beside the verified `SHA256SUMS`. From the tap root, run the following with Python 3.8 or later.

```sh
python3 scripts/update.py 0.1.1 /path/to/SHA256SUMS --verify-archives
python3 scripts/update.py 0.1.1 /path/to/SHA256SUMS --verify-archives --check
python3 -B -m unittest discover -s scripts
ruby -c Formula/ehbom.rb
git diff -- Formula/ehbom.rb
```

The generator accepts a stable version without a leading `v`. The manifest must contain exactly one entry for each of the darwin, linux and windows targets on arm64 and amd64. The two Windows ZIP files are excluded from the formula. Only the four macOS and Linux tarballs are checked by `--verify-archives`. Running with `--check` leaves the formula unchanged.

Report security issues [privately](https://github.com/EmbedHarbor/ehbom/security/advisories/new). This tap uses the [Apache License 2.0](LICENSE).
