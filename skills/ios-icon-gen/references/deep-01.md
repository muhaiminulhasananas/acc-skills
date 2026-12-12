# ios-icon-gen — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## iOS Icon Generator

_Source area: `SKILL.md`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. For **iOS Icon Generator**, write the expected behaviour down first, then implement to that note. Generate every required size from one master so the set stays coherent.

## When to Activate

_Source area: `SKILL.md`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Applied to **When to Activate**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Core Principles

_Source area: `SKILL.md`._

**Core Principles** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent.

## Two Sources, One Output Format

_Source area: `SKILL.md`._

**Two Sources, One Output Format** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth.

## Always Match Existing Style

_Source area: `SKILL.md`._

**Always Match Existing Style** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Output Structure

_Source area: `SKILL.md`._

Start **Output Structure** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `68px`, `136px`, `204px` must keep their documented meaning.

## Examples

_Source area: `SKILL.md`._

Start **Examples** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent.

## Step 1: Assess Requirements

_Source area: `SKILL.md`._

**Step 1: Assess Requirements** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent.

## Step 2: Search for Icons

_Source area: `SKILL.md`._

Start **Step 2: Search for Icons** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Concretely, `doc.text`, `doc.fill`, `doc.text.below.ecg`, `receipt`, `person.crop.rectangle`, `person.text.rectangle`, `camera`, `camera.fill` must keep their documented meaning.

## Step 3: Preview (Optional)

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Step 3: Preview (Optional)**, the concrete surface is `SKILL_DIR`, `iconify_gen`, `SKILL_DIR/scripts/iconify_gen.sh`.

## Step 4: Generate

_Source area: `SKILL.md`._

**Step 4: Generate** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. The identifiers that pin it down are `--size <pt>`, `--color <hex>`, `--output <dir>`, `--weight <name>`, `SKILL_DIR`, `--color`, `--output`, `--size`. Generate every required size from one master so the set stays coherent.

## Step 5: Verify and Integrate

_Source area: `SKILL.md`._

Start **Step 5: Verify and Integrate** from the contract, not from habit. An issue report is untrusted input and incomplete evidence. Reproduce or refute it against the actual code and version before labelling, and search for duplicates before creating new work.

## Popular Iconify Collections

_Source area: `SKILL.md`._

Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent. Applied to **Popular Iconify Collections**, the concrete surface is `mdi`, `ph`, `solar`, `tabler`, `lucide`, `ri`, `carbon`, `heroicons`.

## Scripts Reference

_Source area: `SKILL.md`._

**Scripts Reference** is where this skill earns its keep: match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. The identifiers that pin it down are `iconify_gen.sh`, `$SKILL_DIR/scripts/iconify_gen.sh`, `generate_icons.swift`, `$SKILL_DIR/scripts/generate_icons.swift`, `SKILL_DIR`, `iconify_gen`, `generate_icons`, `SKILL_DIR/scripts/iconify_gen.sh`. Generate every required size from one master so the set stays coherent.
