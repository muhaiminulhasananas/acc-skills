# generating-python-installer — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## 常见问题 (FAQ)

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **常见问题 (FAQ)**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Smoke-test every feature touching an excluded module.
2. Record the exclusion list with reasons in version control.
3. Measure baseline size and cold-start time.
4. Exclude test, doc and type-stub payloads first.
5. Trim framework plugins and duplicate native libraries.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Q1: 安装后双击程序无反应？

_Source area: `SKILL.md`._

Start **Q1: 安装后双击程序无反应？** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## Q2: 安装包体积过大？

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Q2: 安装包体积过大？**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Q3: 杀毒软件误报？

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Q3: 杀毒软件误报？**, the concrete surface is `DigiCert`.

## Q4: 安装时提示 Windows 已保护你的电脑？

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **Q4: 安装时提示 Windows 已保护你的电脑？**, write the expected behaviour down first, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 实战问题处理记录（更新 2026-02-07）

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **实战问题处理记录（更新 2026-02-07）**, write the expected behaviour down first in terms of `--standalone`, `PYTHONIOENCODING=utf-8`, `x64`, `ArchitecturesInstallIn64BitMode=x64compatible`, `--disable-console`, `--windows-console-mode=disable`, `_nuitka_temp.exe`, `ASCII`, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 优化效果预期

_Source area: `SKILL.md`._

**优化效果预期** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `--lto=yes`, `PASS`, `WARNING`, `--lto`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.
