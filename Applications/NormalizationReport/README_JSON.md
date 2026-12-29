# v0.3.1.22 — data-only companion files (test release)

Replace report_template.html and normalization_report_v2.py together. Other Python modules and KNIME node scripts are unchanged. Existing prepare_browser_matrices argument remains accepted for compatibility; no executable wrappers are generated. Rebuild existing reports with rebuild_report.py; this restores the default title unless you reapply your custom name using the KNIME script. Old wrappers are not deleted automatically. Never open old reports from untrusted folders.

Settings: Save report view produces normalization_report.html.view.json. Direct saving remains available with authorized folders; otherwise confirm download and copy beside the report. On a new PC or restricted file:// location, use Load report view file. HTTP and authorized remembered folders can load automatically. Browser-local drafts remain available. Existing view.js can be imported as literal data only if the report fingerprint matches; rebuilding changes the fingerprint because matrix_loader metadata is removed. Do not bypass this check blindly.

Matrices: select the matrices folder once in the sample-pair controls, or select multiple NPZ files. Files are read lazily; existing cache and checksum checks are retained. HTTP and authorized remembered folders can load directly. No NPZ JSON/base64 duplication. Firefox 99 lacks native deflate-raw decompression; use a current compatible browser for NPZ plots. Other diagnostics are unaffected.

This is not a complete security audit. Direct local-file navigation was blocked in the test environment; Chromium tests used set_content and manual file selection. Network-share permissions, remembered folder access, and Firefox behavior require local testing.
