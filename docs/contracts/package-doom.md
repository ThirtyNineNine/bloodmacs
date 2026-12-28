# Contract: packages and Doom

- package.el, package-vc, use-package, straight.el, and autoloads preserve GNU Emacs 32.0.50 behavior.
- Package installation and activation are atomic: interruption/error leaves no partially activated packages or broken autoloads.
- load-path, `package-alist`, `package-activated-list`, `load-history`, and hooks match the oracle.
- Doom Emacs runs without modifications to Doom: DOOMDIR, modules, doom sync/doctor/install, and native-comp fallback all work.
- External packages and Doom are never edited; all workarounds go strictly through Blood compatibility.
