# generating-python-installer — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## 三、GUI 框架专用优化

_Source area: `SKILL.md`._

Start **三、GUI 框架专用优化** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `--standalone`, `--windows-console-mode`, `--lto`, `--jobs`, `--enable-plugin`, `--noinclude-pytest-mode`, `--noinclude-setuptools-mode`, `--nofollow-import-to` must keep their documented meaning.

## 四、一键编译脚本模板

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **四、一键编译脚本模板**, the concrete surface is `build_optimized.bat`, `APP_NAME`, `MAIN_FILE`, `ICON_FILE`, `CPU_CORES`, `NUMBER_OF_PROCESSORS`, `BUILD_JOBS`, `EXCLUDE_MODULES`.

## 五、dist 瘦身脚本（参考项目级别清理）

_Source area: `SKILL.md`._

**五、dist 瘦身脚本（参考项目级别清理）** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `slim_dist.ps1`, `METADATA`, `RECORD`, `INSTALLER`, `1MB`, `323 MB`, `150 MB`, `DistPath`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

**Key specifics to preserve**

- `slim_dist.ps1` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `METADATA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `RECORD` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `INSTALLER` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1MB` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `323 MB` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `150 MB` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `DistPath` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ErrorActionPreference` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ForegroundColor` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## 六、DLL 依赖分析工具

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **六、DLL 依赖分析工具**, the concrete surface is `analyze_dlls.py`, `WARNING`, `93.23 MB`, `26.85 MB`, `15.25 MB`, `3MB`, `18.48 MB`, `5.13 MB`.

## 完整优化工作流

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **完整优化工作流**, that means naming the exact inputs, outputs and failure modes before touching anything.

## 步骤 1：修改编译脚本配置

_Source area: `SKILL.md`._

**步骤 1：修改编译脚本配置** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `build_optimized.bat`, `APP_NAME`, `MAIN_FILE`, `ICON_FILE`, `build_optimized`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 步骤 2：一键编译+瘦身

_Source area: `SKILL.md`._

**步骤 2：一键编译+瘦身** is where this skill earns its keep: shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. The identifiers that pin it down are `build_optimized`. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 步骤 3：分析 DLL 依赖

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. For **步骤 3：分析 DLL 依赖**, write the expected behaviour down first in terms of `analyze_dlls`, `dist/你的软件名.dist`, `python analyze_dlls`, then implement to that note. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone.

## 步骤 4：根据分析结果优化

_Source area: `SKILL.md`._

Start **步骤 4：根据分析结果优化** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `--nofollow-import-to`, `QtWebEngine`, `QtCharts`, `python
pip` must keep their documented meaning.

## VC++ 运行库处理方案

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **VC++ 运行库处理方案**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Record the exclusion list with reasons in version control.
2. Measure baseline size and cold-start time.
3. Exclude test, doc and type-stub payloads first.
4. Trim framework plugins and duplicate native libraries.
5. Smoke-test every feature touching an excluded module.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## 方案一：静态链接（推荐）

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **方案一：静态链接（推荐）**, the concrete surface is `--static-libpython`.

## 方案二：捆绑运行库安装（商业发布推荐）

_Source area: `SKILL.md`._

Start **方案二：捆绑运行库安装（商业发布推荐）** from the contract, not from habit. Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Concretely, `WARNING`, `MySourceDir`, `DestDir`, `StatusMsg`, `vc_redist` must keep their documented meaning.

## Inno Setup 脚本模板（商业终极版）

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Inno Setup 脚本模板（商业终极版）**, write the expected behaviour down first in terms of `WARNING`, `LZMA2`, `APP_NAME`, `APP_VERSION`, `PUBLISHER`, `APP_URL`, `EXE_NAME`, `SOURCE_DIR`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## 占位符说明

_Source area: `SKILL.md`._

Shrink a Python bundle by measuring first and cutting one class of payload at a time, smoke-testing after each cut. Dynamic imports mean exclusion lists must be proven by running features, not by reading import graphs alone. Applied to **占位符说明**, the concrete surface is `{{APP_NAME}}`, `红墨批注`, `{{APP_VERSION}}`, `1.0.0`, `{{PUBLISHER}}`, `MyCompany`, `{{APP_URL}}`, `https://example.com`.
