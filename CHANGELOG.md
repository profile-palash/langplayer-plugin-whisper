# Changelog

## 1.0.2 - 2027-01-01

- Manifest-only update for LangPlayer's pluggable add-on core: the
  speech entry and the model catalogue (name, size, download link and
  SHA-256 for each model) are now declared in `plugin.json`, matching
  `models.json`, which older LangPlayer versions still read. No
  behaviour change; it still works with LangPlayer 0.1.16.
