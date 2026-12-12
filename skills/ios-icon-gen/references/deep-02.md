# ios-icon-gen — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Best Practices

_Source area: `SKILL.md`._

Start **Best Practices** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Concretely, `--output ./Assets.xcassets/icons`, `--output` must keep their documented meaning.

## Anti-Patterns

_Source area: `SKILL.md`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Applied to **Anti-Patterns**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Implementation unit: parseColor

_Source area: `scripts/generate_icons.swift`._

**Implementation unit: parseColor** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent.

## Implementation unit: parseWeight

_Source area: `scripts/generate_icons.swift`._

Start **Implementation unit: parseWeight** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Concretely, `MARK`, `IconError`, `CustomStringConvertible` must keep their documented meaning.

## Implementation unit: generateIcon

_Source area: `scripts/generate_icons.swift`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Applied to **Implementation unit: generateIcon**, the concrete surface is `IconSpec`, `FileManager`, `IconError`, `SymbolConfiguration`.

## Implementation unit: requireOptionValue

_Source area: `scripts/generate_icons.swift`._

**Implementation unit: requireOptionValue** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. The identifiers that pin it down are `ERROR`, `MARK`, `--help`, `--size`, `--color`, `--weight`, `--output`, `CommandLine`. Generate every required size from one master so the set stays coherent.

## Command and environment surface of generate_icons.swift

_Source area: `scripts/generate_icons.swift`._

Start **Command and environment surface of generate_icons.swift** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `--color`, `--help`, `--output`, `--size`, `--weight`, `ERROR`, `WARNING` must keep their documented meaning.

## Implementation unit: require_value

_Source area: `scripts/iconify_gen.sh`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Applied to **Implementation unit: require_value**, the concrete surface is `ERROR`, `--size`, `--color`, `--output`, `--prefix`, `--limit`, `require_value`, `iconify_gen`.

## Implementation unit: usage

_Source area: `scripts/iconify_gen.sh`._

**Implementation unit: usage** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. The identifiers that pin it down are `--size`, `--color`, `--output`, `--prefix`, `--limit`, `iconify_gen`. Generate every required size from one master so the set stays coherent.

## Implementation unit: search_icons

_Source area: `scripts/iconify_gen.sh`._

Start **Implementation unit: search_icons** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Concretely, `LIMIT`, `API_BASE`, `CURL_OPTS`, `ERROR`, `--prefix`, `--limit`, `search_icons`, `require_value` must keep their documented meaning.

## Implementation unit: list_collections

_Source area: `scripts/iconify_gen.sh`._

Start **Implementation unit: list_collections** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Concretely, `CURL_OPTS`, `API_BASE`, `ERROR`, `list_collections`, `preview_icon`, `icon_id` must keep their documented meaning.

## Implementation unit: preview_icon

_Source area: `scripts/iconify_gen.sh`._

Separate gathering evidence from judging it. For **Implementation unit: preview_icon**, write the expected behaviour down first in terms of `API_BASE`, `COLOR`, `CURL_OPTS`, `ERROR`, `WARNING`, `SIZE`, `--out`, `--size`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Implementation unit: generate_icon

_Source area: `scripts/iconify_gen.sh`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. For **Implementation unit: generate_icon**, write the expected behaviour down first in terms of `SIZE`, `COLOR`, `OUTPUT`, `--size`, `--color`, `--output`, `generate_icon`, `icon_id`, then implement to that note. Generate every required size from one master so the set stays coherent.

## Command and environment surface of iconify_gen.sh

_Source area: `scripts/iconify_gen.sh`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Command and environment surface of iconify_gen.sh**, the concrete surface is `--color`, `--connect-timeout`, `--fail`, `--help`, `--limit`, `--max-time`, `--out`, `--output`.
