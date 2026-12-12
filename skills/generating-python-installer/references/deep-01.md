# generating-python-installer — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Generating Python Installer (Commercial-Grade)

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Generating Python Installer (Commercial-Grade)**, that means naming the exact inputs, outputs and failure modes before touching anything.

## When to Activate

_Source area: `SKILL.md`._

Start **When to Activate** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `dist` must keep their documented meaning.

## How It Works

_Source area: `SKILL.md`._

**How It Works** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `dist`, `LZMA2`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## Examples

_Source area: `SKILL.md`._

**Examples** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `dist`, `opencv-python-headless`, `opengl32sw`, `400 MB`, `WebEngine`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 核心理念

_Source area: `SKILL.md`._

Start **核心理念** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 实战参考案例（生产级 PySide2 桌面应用，323 MB，含 OpenCV / Playwright）

_Source area: `SKILL.md`._

**实战参考案例（生产级 PySide2 桌面应用，323 MB，含 OpenCV / Playwright）** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 项目概况

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **项目概况**, write the expected behaviour down first in terms of `323 MB`, `22.52 MB`, `62.38 MB`, `76.74 MB`, `93.23 MB`, `PyInstaller`, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 关键优化策略

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **关键优化策略**, write the expected behaviour down first in terms of `PASS`, `0.74 MB`, `base_library`, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 体积分布

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **体积分布**, the concrete surface is `76.74 MB`, `62.38 MB`, `22.52 MB`, `161.36 MB`, `WebEngine`.

## 预期效果对比

_Source area: `SKILL.md`._

**预期效果对比** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `250 MB`, `120 MB`, `400 MB`, `323 MB`, `600 MB`, `350 MB`, `PyQt`, `PySide`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 核心工作流 (Workflow) - WARNING: 严格执行

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **核心工作流 (Workflow) - WARNING: 严格执行**, the concrete surface is `红墨批注`, `1.0.0`, `YourCompany`, `RedInk.exe`, `D:\project\dist`, `D:\project\output`, `D:\project\icon.ico`, `https://example.com`.

## Nuitka 极限优化编译（基于 参考项目经验）

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **Nuitka 极限优化编译（基于 参考项目经验）**, that means naming the exact inputs, outputs and failure modes before touching anything.

## 一、32 位 vs 64 位选择策略

_Source area: `SKILL.md`._

Start **一、32 位 vs 64 位选择策略** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `PASS`, `--standalone`, `4.5 MB`, `3.8 MB`, `8 MB`, `5 MB`, `30 MB`, `20 MB` must keep their documented meaning.

## 二、模块排除清单（参考项目验证过的）

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **二、模块排除清单（参考项目验证过的）**, write the expected behaviour down first in terms of `50 MB`, `pkg_resources`, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.
