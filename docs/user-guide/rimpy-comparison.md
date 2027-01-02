---
title: RimSort vs RimPy
nav_order: 9
layout: default
parent: User Guide
permalink: user-guide/rimpy-comparison
---

# RimSort vs RimPy

{: .no_toc}

This page compares RimSort with RimPy, another mod manager for RimWorld. RimSort features come from this documentation site. RimPy features come only from RimPy's own [README][RimPy README] and [wiki][RimPy Wiki], which were last edited in October 2021.

## Table of Contents

{: .no_toc .text-delta }

1. TOC
{:toc}

## Feature Comparison

✅ means the feature is documented. ❓ means the RimPy README and wiki do not mention it. RimPy may still have the feature.

| Feature | RimSort | RimPy |
| --- | :---: | :---: |
| Free and open source | ✅ | ❓[^license] |
| Windows | ✅ | ✅ |
| macOS | ✅ | ❓[^unmentioned] |
| Linux | ✅ | ✅ |
| Automatic load order sorting | ✅ | ✅ |
| Sorting rules from each mod's `About.xml` | ✅ | ✅ |
| Community rules database | ✅ | ✅ |
| User-created sorting rules | ✅ | ✅ |
| Download Workshop mods with SteamCMD | ✅ | ✅ |
| Launch the game | ✅ | ✅ |
| Live warnings for missing dependencies and incompatibilities | ✅ | ❓[^unmentioned] |
| Import and export mod lists | ✅ | ❓[^unmentioned] |
| Search bar to filter mod lists | ✅ | ❓[^unmentioned] |
| Git mods | ✅ | ❓[^unmentioned] |
| Texture optimization (todds) | ✅ | ❓[^unmentioned] |
| Command-line interface | ✅ | ❓[^unmentioned] |

## Notes

- RimSort reads and writes the `communityRules.json` and `db.json` schemas used by Paladin's RimPy Community Mod Manager Database. See [Databases](databases) and [DB Builder](db-builder).
- RimSort stores user rules in `userRules.json`. RimPy stores them in `userCreatedRules.json`.
- RimPy sorts mods alphabetically before it applies rules. For how RimSort's algorithms differ, see [Sorting Algorithms](sorting-algorithms).

## Sources

RimSort:

- [Home](../): license, supported platforms, search bar, Git mods, todds, core and additional features
- [Basic Usage](basic-usage): mod list import and export, warnings, game launch, rules databases
- [Databases](databases): community rules and user rules databases
- [SteamCMD & Workshop Browser](steamcmd-browser): SteamCMD downloads
- [CLI Reference](cli-reference): command-line interface

RimPy:

- [RimPy README][RimPy README]
- [Wiki: Autosorting](https://github.com/rimpy-custom/RimPy/wiki/Autosorting): sorting steps, `About.xml` rules, community rules, user rules
- [Wiki: How To Create Load Order Rules](https://github.com/rimpy-custom/RimPy/wiki/How-To-Create-Load-Order-Rules-(read-this-before-any-rules-creation!)): creating user rules
- [Wiki: FAQ](https://github.com/rimpy-custom/RimPy/wiki/0_FAQ): `Rimpy.exe` (Windows), Linux, SteamCMD downloader, launching the game, `userCreatedRules.json`
- [Wiki: Video guides](https://github.com/rimpy-custom/RimPy/wiki/Video-guides): Linux version, RimPy Downloader

---

[^license]: The RimPy README and wiki do not state a license.
[^unmentioned]: Not mentioned in the RimPy README or wiki.

[RimPy README]: https://github.com/rimpy-custom/RimPy
[RimPy Wiki]: https://github.com/rimpy-custom/RimPy/wiki
